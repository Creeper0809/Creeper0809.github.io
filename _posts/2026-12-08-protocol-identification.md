---
title: "VPN과 네트워크 프로토콜을 구분하는 원리"
date: 2026-12-08 05:00:00 +0900
permalink: /network/protocol-identification/
excerpt: "포트 번호 기반 필터링의 한계, TCP와 UDP 첫 바이트 시그니처를 읽는 DPI 프로토콜 판별, WireGuard와 OpenVPN 및 IPsec 패킷 구조, 트래픽 패턴과 TLS 핑거프린팅, 우회 기법까지 정리한다."
categories: ["네트워크"]
tags: ["VPN", "DPI", "WireGuard", "OpenVPN", "IPsec", "SOCKS5", "TLS", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 TCP와 UDP 헤더, TLS `ClientHello` 구조, VPN 캡슐화 개념을 바탕으로 방화벽과 게이트웨이가 트래픽의 정체를 판별하는 원리를 설명한다. 아래 글을 먼저 보면 각 프로토콜의 첫 바이트가 어디에서 나오는지 바로 잡힌다.

- [TCP와 UDP](/network/tcp-and-udp/): IP `Protocol` 필드와 TCP, UDP 헤더 구조 정리
- [HTTPS와 TLS가 동작하는 원리](/network/https-and-tls/): TLS `ClientHello`와 `SNI`, `ALPN` 구조 정리
- [VPN이란 무엇인가](/network/what-is-vpn/): L3 VPN 터널 캡슐화와 프록시의 차이 정리
</div>

방화벽이나 보안 프록시를 운영하다 보면 흔히 마주치는 질문이 있다. 사내망에서 외부로 나가는 `443` 포트 트래픽이 진짜 웹 브라우저의 HTTPS 요청인지, 아니면 누군가 `443` 포트에 띄워 둔 SSH 터널이나 개인 VPN인지 게이트웨이는 어떻게 가려낼까.

## 1. 포트 번호만으로 구분할 수 없는 이유

`22`번은 SSH, `443`번은 HTTPS, `51820`번은 WireGuard, `1194`번은 OpenVPN이라는 대응은 어디까지나 IANA와 관례상의 약속이다. 서버 설정 파일에서 포트 숫자만 `443`으로 바꾸면 SSH 데몬도, OpenVPN 서버도, SOCKS5 프록시도 모두 `TCP 443`이나 `UDP 443` 위에서 문제없이 동작한다.

L4 포트 번호만 보고 허용과 차단을 결정하는 전통적인 패킷 필터 방화벽은 이런 포트 위장에 그대로 뚫린다. 그래서 현대 보안 게이트웨이, 차세대 방화벽, 다중 프로토콜 프록시는 L4 헤더 너머의 **페이로드 첫 몇 바이트**를 미리 훔쳐보며 실제 프로토콜을 판별하는 **DPI(Deep Packet Inspection)**를 수행한다.

## 2. 첫 바이트 시그니처로 프로토콜 판별하기

프로토콜은 통신을 시작하는 첫 패킷이나 스트림 앞머리에 고유한 버전 바이트, 메시지 타입, ASCII 키워드를 싣는다. 게이트웨이는 소켓 버퍼의 앞부분을 소비하지 않고 엿보기만 하는 `peek` 방식으로 첫 바이트 패턴을 읽은 뒤 알맞은 파서나 정책 엔진으로 넘긴다.

![게이트웨이가 TCP 스트림과 UDP 패킷의 첫 바이트를 읽어 프로토콜을 분류하고 정책을 적용하는 흐름](/assets/images/network/protocol-identification/protocol-dpi-pipeline.png)

### TCP 스트림 기반 프로토콜

TCP 연결이 수립된 직후 클라이언트가 보내는 첫 바이트만 보아도 대표 프로토콜 대부분이 바로 갈린다.

| 첫 바이트 시그니처 | 판별 프로토콜 | 추가 추출 정보 |
| --- | --- | --- |
| `0x16 0x03 0x01` ~ `0x03` | TLS, HTTPS | `ClientHello` 안의 평문 `SNI`와 `ALPN` |
| `GET `, `POST `, `CONNECT ` 등 ASCII 메서드 | 평문 HTTP, HTTP 프록시 | `Host` 헤더, 요청 경로, `CONNECT` 대상 호스트와 포트 |
| `0x05` + 인증 방식 개수 | SOCKS5 프록시 | 이후 핸드셰이크에서 최종 목적지 도메인이나 IP와 포트 |
| `SSH-2.0-` ASCII 문자열 | SSH | 클라이언트 소프트웨어와 버전 배너 |

실제 프록시 게이트웨이 구현에서도 포트 하나만 열어 두고 첫 바이트가 `0x05`이면 SOCKS5 핸들러로, `CONNECT`나 `GET`이면 HTTP 프록시 핸들러로, `0x16`이면 TLS SNI 파서로 분기하는 멀티플렉싱 패턴을 자주 쓴다.

### UDP와 IP 기반 프로토콜

UDP는 연결 수립 없이 데이터그램이 곧바로 들어오므로 패킷 앞머리 바이트와 패킷 길이, IP 헤더의 `Protocol` 번호를 함께 본다. HTTP/3에 쓰이는 QUIC은 첫 `Initial` 패킷의 최상위 비트가 `1`인 Long Header로 시작하고 증폭 공격 방지를 위해 최소 1200바이트 이상으로 패딩되어 날아오는 특징이 뚜렷하다.

## 3. 주요 VPN 프로토콜의 패킷 시그니처

기업망이나 통신사 장비가 VPN 트래픽을 탐지할 때는 각 VPN 프로토콜의 핸드셰이크 헤더 구조가 가장 직접적인 단서가 된다.

![WireGuard, OpenVPN, IPsec NAT-T, TLS 1.3의 초기 핸드셰이크 바이트 시그니처 비교](/assets/images/network/protocol-identification/vpn-wire-signatures.png)

### WireGuard

WireGuard는 UDP 위에서 동작하며 모든 패킷이 **1바이트 메시지 타입과 3바이트 `0x00` 예약 영역**으로 시작한다.

- `0x01 0x00 0x00 0x00`: **Handshake Initiation** 메시지이며 UDP 페이로드 크기가 정확히 **148바이트**로 고정되어 있다.
- `0x02 0x00 0x00 0x00`: **Handshake Response** 메시지이며 크기가 정확히 **92바이트**다.
- `0x03 0x00 0x00 0x00`: 부하 방어용 **Cookie Reply**이며 **64바이트**다.
- `0x04 0x00 0x00 0x00`: 세션 수립 이후 암호화된 IP 패킷을 나르는 **Transport Data**다.

포트 번호를 `51820` 대신 `443`이나 `53`으로 바꿔도, 148바이트 패킷이 `01 00 00 00`으로 나가고 바로 이어 92바이트 응답이 `02 00 00 00`으로 돌아오는 패턴이 뚜렷해 DPI 장비에서 매우 높은 정확도로 탐지된다.

### OpenVPN

표준 TLS 모드의 OpenVPN은 UDP 페이로드 첫 바이트를 상위 5비트 **Opcode**와 하위 3비트 **Key ID**로 쪼개 쓴다. TCP 모드로 실행할 때는 이 바이트 앞에 2바이트 길이 필드가 먼저 붙는다.

클라이언트가 연결을 시작하는 `P_CONTROL_HARD_RESET_CLIENT_V2` 패킷은 Opcode `7`과 Key ID `0`이 합쳐져 **`0x38`** 바이트로 시작하며 바로 뒤에 8바이트 랜덤 `Session ID`가 따라온다. 이어지는 제어 패킷 안에는 표준 TLS 핸드셰이크가 실려 오간다. 기본 설정 상태에서는 이 `0x38` 헤더와 패킷 구조가 그대로 드러난다.

### IPsec

IPsec은 프로토콜 번호와 포트 조합 자체가 명확하다.

- **네이티브 IPsec**: L4로 TCP나 UDP를 거치지 않고 IPv4 헤더의 `Protocol` 필드에 암호화 페이로드인 **ESP(Encapsulating Security Payload)**의 `50`이나 인증 헤더인 **AH(Authentication Header)**의 `51`을 직접 적는다. 키 교환은 `UDP 500` 포트의 **IKEv2(Internet Key Exchange Version 2)**가 맡는다.
- **NAT 통과용 NAT-T**: 중간에 NAT 공유기가 있으면 IP 프로토콜 `50`이 포트 번호가 없어 NAPT 변환에 실패한다. 그래서 IKEv2와 ESP를 모두 **`UDP 4500`** 안으로 감싼다. 이때 첫 4바이트가 `0x00000000` Non-ESP 마커이면 IKEv2 제어 메시지이고 `0`이 아닌 32비트 **SPI(Security Parameters Index)**로 시작하면 암호화된 ESP 데이터 패킷으로 구분한다.

## 4. 트래픽 패턴과 행동 기반 탐지

단순 첫 바이트 시그니처는 암호화나 난독화가 덧씌워지면 무력해질 수 있다. 그래서 실무 탐지 시스템은 패킷의 **행동 특성**을 함께 분석한다.

- **패킷 크기와 왕복 순서**: 암호화된 본문을 읽지 못해도 첫 요청과 응답의 바이트 크기 쌍, 주기적으로 일정 간격마다 오가는 Keepalive 패킷, MTU 한계 근처로 꽉 채워진 대용량 터널 프레임 분포는 일반 웹 브라우징과 뚜렷하게 다르다.
- **엔트로피 분석**: 평문 프로토콜과 달리 전체 헤더까지 난독화한 VPN 패킷은 바이트 분포가 완전한 무작위에 가까워 샤논 엔트로피가 매우 높게 측정된다.
- **TLS 핑거프린팅**: HTTPS처럼 위장한 클라이언트라도 `ClientHello` 안에 실어 보내는 TLS 버전, 암호 스위트 목록, 확장 필드 조합과 순서는 크롬 브라우저, 파이썬 `requests`, Go `crypto/tls`, VPN 클라이언트마다 제각각이다. 이 조합을 해시나 구조화 문자열로 뽑아 클라이언트를 식별하는 기법이 **JA3**와 최신 표준인 **JA4**다.

## 5. 프로토콜 식별의 한계와 위장 기법

프로토콜을 찾아내려는 DPI와 이를 숨기려는 위장 기술은 계속 쫓고 쫓기는 관계다.

OpenVPN은 `tls-crypt` 옵션을 켜면 제어 채널의 `0x38` 헤더까지 사전 공유 키로 암호화해 정적 시그니처를 지운다. WireGuard 기반 변종이나 우회 프록시들은 패킷 앞머리에 가짜 헤더와 무작위 패딩을 섞거나, 아예 일반 HTTPS와 똑같은 TLS 1.3 세션 안에 WebSocket이나 HTTP/2 스트림을 파서 터널을 숨긴다. 여기에 `ClientHello` 내부까지 암호화하는 ECH가 확산되면 외부 관찰자가 평문 SNI조차 보기 어려워진다.

그래서 기업 보안 네트워크는 블랙리스트 방식으로 모든 우회 VPN을 일일이 잡아내려 하기보다 두 가지 전략을 결합한다. 첫째, 방화벽에서 직접 외부로 나가는 경로를 막고 **허가된 사내 프록시와 VPN 게이트웨이만 출구로 강제**한다. 둘째, HTTPS 트래픽 내부까지 정책 검사가 필요한 구간에서는 프록시가 직접 **TLS 복호화**를 수행한다. 이 TLS 복호화가 인증서 체인 위에서 실제로 어떻게 동작하고 어떤 예외가 생기는지는 [프록시의 TLS 복호화가 동작하는 원리](/network/tls-inspection/) 글에서 이어서 정리한다.

## 6. 리눅스 확인 명령어

리눅스에서는 `tcpdump`나 `tshark`로 실제 패킷의 첫 바이트 16진수 덤프와 TLS SNI를 직접 눈으로 확인할 수 있다.

```bash
# UDP 51820 패킷의 IP, UDP 헤더와 WireGuard 첫 바이트 16진수 덤프 확인
sudo tcpdump -i any -nn -X -c 4 'udp port 51820'

# TCP 443 트래픽에서 TLS ClientHello의 SNI 호스트 이름만 실시간 추출
sudo tshark -i any -Y 'tls.handshake.extensions_server_name' \
  -T fields -e ip.src -e ip.dst -e tls.handshake.extensions_server_name
```

`tcpdump -X` 출력에서 UDP 8바이트 헤더 바로 다음 바이트가 `0100 0000`으로 시작하고 길이가 148바이트라면 WireGuard Handshake Initiation 패킷임을 바로 확인할 수 있다.

## 참고 자료

- [WireGuard - Protocol & Cryptography](https://www.wireguard.com/protocol/)
- [RFC 7296 - Internet Key Exchange Protocol Version 2 (IKEv2)](https://datatracker.ietf.org/doc/html/rfc7296)
- [RFC 4303 - IP Encapsulating Security Payload (ESP)](https://datatracker.ietf.org/doc/html/rfc4303)
- [RFC 1928 - SOCKS Protocol Version 5](https://datatracker.ietf.org/doc/html/rfc1928)
- [RFC 4253 - The Secure Shell (SSH) Transport Layer Protocol](https://datatracker.ietf.org/doc/html/rfc4253)
- [RFC 8446 - The Transport Layer Security (TLS) Protocol Version 1.3](https://datatracker.ietf.org/doc/html/rfc8446)

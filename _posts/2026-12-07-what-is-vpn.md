---
title: "VPN이란 무엇인가: 패킷이 터널을 통과하는 원리"
date: 2026-12-07 00:00:00 +0900
permalink: /network/what-is-vpn/
excerpt: "공용 인터넷 위에 암호화된 사설 경로를 만드는 VPN의 동작 원리를 TUN 인터페이스, 라우팅 테이블, 캡슐화, SNAT, MTU 관점에서 정리한다."
categories: ["네트워크"]
tags: ["VPN", "프록시", "네트워크", "TUN", "라우팅", "NAT", "MTU", "리눅스"]
toc: true
---

카페 와이파이나 재택 환경에서 사내 서버에 접속할 때 보통 VPN을 켠다. 사용자 입장에서는 버튼 하나 누르면 사내망이 열리는 도구처럼 보인다. 네트워크 관점에서 안쪽을 들여다보면 운영체제의 라우팅 테이블과 가상 인터페이스, 패킷 캡슐화, 주소 변환이 순서대로 맞물려 돌아가는 구조다.

이 글에서는 클라이언트 가상 IP `10.10.0.2`, VPN 게이트웨이 공인 IP `203.0.113.10`, 사내 서버 `198.51.100.20`이라는 하나의 예시를 끝까지 따라가며 VPN 터널이 실제로 패킷을 어떻게 옮기는지 정리한다. 예시의 `203.0.113.0/24`와 `198.51.100.0/24`는 문서용 예약 대역이다. [RFC 5737 문서용 IPv4 주소 대역](https://www.rfc-editor.org/rfc/rfc5737.html)

## 1. 왜 VPN을 쓰는가

공용 인터넷은 여러 사업자의 라우터를 거치는 개방된 망이다. 암호화되지 않은 패킷은 중간 구간에서 읽히거나 바뀔 수 있다. 외부에 있는 직원 PC마다 회사까지 물리적 전용선을 깔기에는 비용과 운영 부담이 너무 크다.

VPN(Virtual Private Network)은 기존 공용 인터넷망 위에 암호화된 논리 터널을 만들어 사설망처럼 쓰는 방식이다. 실무에서는 크게 두 가지 목적에 쓴다. 외부의 직원이 사내 시스템에 안전하게 붙기 위해 쓰거나, 사내에서 나가는 트래픽을 하나의 게이트웨이로 모아 보안 정책과 감사 로그를 한곳에서 관리하려는 목적이다.

| 비교 항목 | 공용 인터넷 직접 통신 | VPN 터널 경유 통신 |
| --- | --- | --- |
| 중간 라우터가 보는 내용 | 바깥 IP 헤더와 전송 계층 정보, 평문이면 본문까지 노출 | 바깥쪽 터널 IP와 UDP 헤더만 노출, 안쪽 IP와 데이터는 암호화 |
| 목적지 서버가 보는 출발지 | 사용자 회선의 공인 IP | VPN 게이트웨이 IP 또는 할당된 VPN 내부 IP |
| 중앙 보안 정책과 감사 | 단말마다 흩어져 통제하기 어려움 | 게이트웨이 출구에서 일괄 통제와 기록 가능 |

## 2. 패킷은 운영체제 안에서 어떻게 터널로 들어가는가

브라우저나 터미널 같은 애플리케이션은 자신이 VPN 위에서 동작한다는 사실을 모른다. 평소처럼 목적지 IP(`198.51.100.20`)를 적어 소켓으로 데이터를 보낸다. 패킷의 방향을 바꾸는 주체는 운영체제 커널의 라우팅 테이블이다.

![패킷이 운영체제 안에서 TUN과 캡슐화를 거쳐 목적지 서버로 가는 흐름](/assets/images/network/what-is-vpn/vpn-packet-flow.png)

### 가상 인터페이스 TUN과 라우팅 테이블

VPN 클라이언트를 켜면 운영체제에 `TUN`이라는 가상 네트워크 인터페이스가 생긴다. 물리 랜카드(`eth0`)로 향한 패킷은 드라이버를 거쳐 실제 유무선 링크로 나간다. 반면 `TUN`으로 향한 IP 패킷은 유저스페이스의 VPN 프로세스가 파일 디스크립터를 통해 읽어 들인다. `TUN`은 L3(IP 패킷) 단위로 동작하고 같은 계열의 `TAP`은 L2(이더넷 프레임) 단위로 동작한다는 차이가 있다. [Linux 커널 TUN/TAP 드라이버 문서](https://www.kernel.org/doc/html/latest/networking/tuntap.html)

클라이언트 PC에서 사내 대역(`198.51.100.0/24`)만 VPN으로 보내도록 설정했다면 리눅스 라우팅 테이블은 아래 모양에 가깝다.

```text
default via 192.168.0.1 dev eth0
10.10.0.0/24 dev tun0 proto kernel scope link src 10.10.0.2
198.51.100.0/24 dev tun0 scope link
203.0.113.10 via 192.168.0.1 dev eth0
```

커널은 목적지 IP와 가장 길게 일치하는 경로(Longest Prefix Match)를 고른다. 목적지가 `198.51.100.20`이면 세 번째 규칙이 선택되어 패킷이 `tun0`으로 들어간다. CIDR 표기와 Longest Prefix Match 동작 방식은 [IP 주소와 서브넷, CIDR, 라우팅 테이블이 동작하는 원리](/network/ip-subnet-cidr-routing/) 글에 따로 정리해 두었다.

### 캡슐화와 게이트웨이의 SNAT

`tun0`으로 들어간 패킷은 VPN 클라이언트를 거쳐 바깥쪽 UDP 패킷 안에 통째로 실린다. 이렇게 원본 IP 패킷 전체를 암호화한 뒤 새 IP 헤더를 덧씌우는 방식을 터널 모드 캡슐화(Encapsulation)라고 한다. [RFC 4301 터널 모드 설명](https://www.rfc-editor.org/rfc/rfc4301.html)

패킷이 각 구간을 지날 때 출발지와 목적지가 어떻게 바뀌는지 표로 따라가면 전체 구조가 분명해진다.

| 구간 | 바깥쪽 헤더 (공용망 노출) | 안쪽 원본 IP 패킷 | 설명 |
| --- | --- | --- | --- |
| 앱 생성 직후 | 없음 | `10.10.0.2 -> 198.51.100.20` | 라우팅 테이블이 `tun0`으로 전달 |
| 공용 인터넷 이동 중 | `로컬/공인 IP -> 203.0.113.10 (UDP)` | 암호화됨 | 중간 라우터는 바깥 헤더만 확인 |
| 게이트웨이 복호화 직후 | 제거됨 | `10.10.0.2 -> 198.51.100.20` | 터널 껍질을 벗겨 원본 패킷 복원 |
| 사내 서버로 전달 (SNAT 후) | 없음 | `게이트웨이 내부 IP -> 198.51.100.20` | 응답이 게이트웨이로 돌아오게 출발지 변경 |

마지막 단계에서 SNAT(Source NAT)이 자주 필요한 이유가 있다. 목적지 서버(`198.51.100.20`)나 외부 인터넷 서버는 `10.10.0.2`라는 VPN 사설 대역으로 되돌아가는 라우팅 경로를 모르는 경우가 많다. 출발지 IP를 그대로 두면 서버가 응답을 보낼 길을 찾지 못해 통신이 끊긴다.

그래서 VPN 게이트웨이는 패킷을 바깥으로 내보낼 때 출발지 IP를 자기 인터페이스의 IP로 바꾸고 그 매핑을 NAT 테이블에 기록해 둔다. 서버의 응답이 게이트웨이로 돌아오면 NAT 테이블을 조회해 목적지를 다시 `10.10.0.2`로 되돌린 뒤 암호화해 클라이언트로 보낸다. [RFC 3022 Traditional NAT](https://datatracker.ietf.org/doc/html/rfc3022)

## 3. Split-Tunneling과 Full-Tunneling

VPN을 켰을 때 어떤 목적지까지 `TUN`으로 보낼지는 라우팅 테이블 규칙으로 갈린다.

![Split-Tunneling과 Full-Tunneling 라우팅 경로 비교](/assets/images/network/what-is-vpn/vpn-split-vs-full.png)

Split-Tunneling은 사내망 IP 대역처럼 지정된 목적지만 `TUN`으로 보낸다. 일반 웹 서핑이나 영상 스트리밍 같은 나머지 트래픽은 사용자의 원래 인터넷 회선(`eth0`)으로 바로 나간다. 게이트웨이 대역폭 부담이 줄고 사용자 체감 속도도 빠르다. 대신 터널을 타지 않는 외부 트래픽은 게이트웨이가 관측하거나 통제할 수 없다.

Full-Tunneling은 기본 경로(`0.0.0.0/0`, IPv6는 `::/0`)까지 전부 `TUN`으로 돌린다. 사용자의 모든 패킷이 VPN 게이트웨이를 통과하므로 중앙에서 일관된 보안 정책을 적용하고 감사 로그를 남기기 좋다.

| 구분 | Split-Tunneling | Full-Tunneling |
| --- | --- | --- |
| `TUN`으로 가는 트래픽 | 지정한 사내 대역만 | 기본 경로(`0.0.0.0/0`) 전체 |
| 게이트웨이 트래픽 부하 | 상대적으로 낮음 | 모든 사용자 트래픽이 집중됨 |
| 중앙 보안 정책과 감사 범위 | 사내 대역 통신에 한정 | 외부 인터넷 요청까지 일괄 통제 |
| 게이트웨이 장애 시 영향 | 사내망 접근만 중단 | 사용자의 일반 인터넷 연결까지 중단 |

### Full-Tunneling에서 챙겨야 하는 라우팅 예외와 장애 범위

Full-Tunneling을 설정할 때 기본 경로를 `tun0`으로만 바꾸면 바로 통신이 막힌다. VPN 클라이언트가 암호화해서 만든 바깥쪽 UDP 패킷의 목적지(`203.0.113.10`)마저 `tun0`으로 다시 빨려 들어가 무한 루프가 생기기 때문이다. 그래서 앞의 라우팅 테이블 예시 마지막 줄처럼 게이트웨이 공인 IP(`203.0.113.10/32`)는 반드시 물리 랜카드(`eth0`)로 나가도록 예외 경로를 잡아 둬야 한다.

운영 측면의 영향 범위도 크다. Split-Tunneling에서는 VPN 게이트웨이가 멈춰도 사내 서버만 못 쓸 뿐 일반 검색이나 메신저는 살아 있다. Full-Tunneling에서는 게이트웨이나 정책 전환에 문제가 생기면 사용자의 인터넷 연결 전체가 끊긴다. 그래서 Full-Tunneling 환경의 게이트웨이는 정책 교체나 장애 복구 경로를 훨씬 보수적으로 설계해야 한다.

## 4. 캡슐화가 만드는 MTU 문제와 블랙홀 장애

VPN을 쓰다 보면 "핑(ICMP)은 잘 가는데 특정 웹페이지나 API 호출만 멈춘다"는 증상을 자주 마주친다. 캡슐화 때문에 생기는 MTU(Maximum Transmission Unit) 초과가 원인인 경우가 많다.

![터널 캡슐화 패킷 구조와 MTU가 줄어드는 이유](/assets/images/network/what-is-vpn/vpn-encapsulation-mtu.png)

일반 이더넷 링크의 MTU는 1500바이트다. 그런데 VPN 터널은 원본 IP 패킷 바깥에 새 IP 헤더(IPv4 20바이트, IPv6 40바이트), UDP 헤더(8바이트), VPN 프로토콜 헤더와 인증 태그(프로토콜에 따라 대략 32바이트 안팎)를 덧붙인다. 합치면 대략 60바이트에서 80바이트 정도가 늘어난다.

`tun0` 인터페이스의 MTU를 이더넷과 똑같이 1500바이트로 두면 어떻게 될까. 앱이 1500바이트짜리 원본 패킷을 보낼 때 캡슐화를 거친 바깥쪽 패킷은 1560바이트를 넘긴다. 이 패킷은 물리 이더넷 링크 한계(1500바이트)를 초과하므로 중간 구간에서 쪼개지거나(단편화) 버려진다.

정상적인 네트워크라면 중간 라우터가 "패킷이 너무 크니 줄여서 보내라"는 ICMP 오류 메시지를 되돌려 주고 송신 측이 경로의 최대 크기를 알아내는 PMTUD(Path MTU Discovery)가 동작한다. [RFC 1191 Path MTU Discovery](https://datatracker.ietf.org/doc/html/rfc1191)

하지만 실무 네트워크의 방화벽 상당수가 보안 설정 탓에 이 ICMP 메시지를 중간에서 막아 버린다. 송신 측은 패킷이 버려졌다는 알림을 받지 못한 채 큰 패킷만 계속 재전송한다. 작은 패킷인 `ping`이나 TCP 핸드셰이크는 통과하지만 실제 데이터가 실린 큰 TLS 핸드셰이크나 HTTP 응답에서 연결이 멈추는 현상(PMTUD 블랙홀)이 여기서 생긴다. [RFC 2923 TCP와 PMTUD 장애](https://www.rfc-editor.org/rfc/rfc2923.html) [RFC 4821 PLPMTUD](https://www.rfc-editor.org/rfc/rfc4821.html)

그래서 실무에서는 VPN 가상 인터페이스의 MTU를 처음부터 1280바이트처럼 보수적으로 낮춰 잡는 경우가 많다. IPv6 표준에서 모든 링크가 반드시 보장해야 하는 최소 MTU가 1280바이트이고 여기에 IPv6 바깥 헤더(40바이트)와 UDP 및 암호화 오버헤드를 더해도 1500바이트 안에 넉넉하게 들어오기 때문이다. [RFC 8200 5절 IPv6 패킷 크기와 최소 MTU 1280](https://datatracker.ietf.org/doc/html/rfc8200#section-5)

### 리눅스에서 경로와 MTU를 직접 확인하는 명령어

VPN을 켠 상태에서 패킷이 어느 인터페이스로 나가고 단편화 없이 통과하는 최대 크기가 얼마인지 아래 명령어로 바로 확인할 수 있다.

```bash
# 1. 특정 목적지 IP가 어느 인터페이스(tun0 vs eth0)로 나가는지 확인
ip route get 198.51.100.20

# 2. 가상 인터페이스에 설정된 현재 MTU 확인
ip link show dev tun0

# 3. 단편화 금지(DF) 플래그를 켜고 1252바이트 페이로드(+ IP 20B + ICMP 8B = 1280B) 통과 시험
ping -c 3 -M do -s 1252 198.51.100.20
```

## 5. 프록시와 VPN은 무엇이 다른가

VPN과 프록시는 둘 다 중간 서버를 거쳐 목적지에 요청을 전달하고 목적지 서버에 보이는 출발지 IP를 바꾼다. 겉으로 보이는 효과만 보면 비슷해 보이지만 동작하는 계층과 적용 범위, 암호화 방식, 요청 내용을 해석하는 수준이 다르다.

![VPN과 프록시의 동작 계층과 적용 범위 비교](/assets/images/network/what-is-vpn/vpn-vs-proxy.png)

프록시(Proxy)는 클라이언트 대신 목적지 서버와 연결을 맺어 요청을 중계하는 서버다. HTTP 프록시는 L7에서 HTTP 요청과 응답을 해석하고 SOCKS5 프록시는 L4~L5 수준에서 TCP나 UDP 스트림을 대신 열어 중계한다. [RFC 9110 3.7절 HTTP Intermediaries](https://www.rfc-editor.org/rfc/rfc9110.html#section-3.7) [RFC 1928 SOCKS Protocol Version 5](https://www.rfc-editor.org/rfc/rfc1928.html)

| 비교 항목 | VPN | 프록시 (HTTP / SOCKS5) |
| --- | --- | --- |
| 주 동작 계층 | L3 (IP 패킷 단위) | L4~L7 (연결 및 애플리케이션 요청 단위) |
| 적용 범위 | OS 라우팅 테이블 기준 단말 전체 또는 지정 대역 | 프록시 설정을 적용한 앱이나 브라우저 연결(명시적 프록시 기준) |
| 앱 측 설정 필요 여부 | 필요 없음 (앱은 터널 존재를 모름) | 보통 `HTTP_PROXY` 환경 변수나 앱 설정 필요 |
| 클라이언트~중계 서버 암호화 | 터널 구간 전체 암호화가 기본 | 별도 TLS 구간(HTTPS 프록시 등)을 두지 않으면 기본 암호화 없음 |
| 요청 내용(L7) 제어 | IP와 포트 수준 통제에 그침 | URL 경로, 메서드, 헤더, 프로토콜 명령 단위로 제어 가능 |

적용 범위의 차이가 운영에서 크게 드러난다. VPN은 OS 커널의 `tun0`과 라우팅 테이블을 거치므로 브라우저, 터미널, DB 클라이언트, 백그라운드 데몬이 따로 설정을 갖지 않아도 모두 같은 터널로 모인다. 반면 명시적 프록시는 `HTTP_PROXY`나 브라우저 설정을 따르는 앱만 프록시를 거치고 설정을 무시하는 앱은 그대로 바깥으로 빠져나간다.

반대로 트래픽 안쪽을 들여다보는 능력은 L7 프록시가 훨씬 높다. VPN 터널 자체는 L3 IP 패킷을 실어 나를 뿐이라 게이트웨이가 확실하게 알 수 있는 정보는 어느 피어가 어느 목적지 IP와 포트로 패킷을 보냈는지 정도다. 같은 사내 API 서버(`198.51.100.20:443`)라도 `GET /health`는 허용하고 `POST /admin/delete`는 막아야 하거나, 같은 MySQL 서버에 붙더라도 조회 쿼리는 두고 테이블을 삭제하는 쿼리만 차단해야 하는 상황에서는 L3 터널과 방화벽 규칙만으로 구분할 수 없다.

### 실무에서 VPN 출구에 L7 프록시를 함께 두는 이유

그래서 사내 접근 제어를 엄격하게 가져가는 환경에서는 두 기술의 역할을 나눠 함께 조합한다. VPN이 단말에서 나오는 트래픽을 누락 없이 암호화해 게이트웨이로 모으고 게이트웨이 출구에 둔 L7 프록시가 TLS, HTTP, DB 프로토콜 단위로 내용을 해석해 정책을 적용한 뒤 원본 서버로 중계하는 구조다. 이렇게 묶어 두면 개별 앱마다 프록시 설정을 강제하지 않아도 투명하게(Transparent) 모든 연결을 L7 검사 경로로 태울 수 있다.

다음 글에서는 요즘 VPN 구현에서 널리 쓰이는 WireGuard가 기존의 IPsec이나 OpenVPN과 어떻게 다른지, 그리고 공개키와 허용 IP를 묶는 Cryptokey Routing이 어떻게 동작하는지 정리한다.

## 참고 자료

- [Linux Kernel Documentation - Universal TUN/TAP device driver](https://www.kernel.org/doc/html/latest/networking/tuntap.html)
- [RFC 5737 - IPv4 Address Blocks Reserved for Documentation](https://www.rfc-editor.org/rfc/rfc5737.html)
- [RFC 4301 - Security Architecture for the Internet Protocol](https://www.rfc-editor.org/rfc/rfc4301.html)
- [RFC 3022 - Traditional IP Network Address Translator (Traditional NAT)](https://datatracker.ietf.org/doc/html/rfc3022)
- [RFC 1191 - Path MTU Discovery](https://datatracker.ietf.org/doc/html/rfc1191)
- [RFC 2923 - TCP Problems with Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc2923.html)
- [RFC 4821 - Packetization Layer Path MTU Discovery](https://www.rfc-editor.org/rfc/rfc4821.html)
- [RFC 8200 Section 5 - Internet Protocol, Version 6 (IPv6) Specification: Packet Size Issues](https://datatracker.ietf.org/doc/html/rfc8200#section-5)
- [RFC 9110 Section 3.7 - HTTP Semantics: Intermediaries](https://www.rfc-editor.org/rfc/rfc9110.html#section-3.7)
- [RFC 1928 - SOCKS Protocol Version 5](https://www.rfc-editor.org/rfc/rfc1928.html)

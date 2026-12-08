---
title: "HTTPS와 TLS가 동작하는 원리"
date: 2026-12-08 02:00:00 +0900
permalink: /network/https-and-tls/
excerpt: "HTTPS가 기밀성, 무결성, 인증을 보장하는 원리를 대칭키와 비대칭키 조합, X.509 인증서 신뢰 체인, TLS 1.2와 TLS 1.3 핸드셰이크, AEAD 레코드 구조, SNI와 mTLS 관점에서 정리한다."
categories: ["네트워크"]
tags: ["HTTPS", "TLS", "암호화", "인증서", "SNI", "mTLS", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 TCP 연결 수립과 HTTP 요청 흐름 위에 암호화 계층이 어떻게 올라가는지 설명한다. 아래 두 글을 먼저 보면 핸드셰이크 RTT와 ALPN 협상이 더 매끄럽게 이어진다.

- [TCP와 UDP](/network/tcp-and-udp/): 3-Way Handshake와 L4 전송 계층 동작 원리
- [HTTP/1.1, HTTP/2, HTTP/3의 차이](/network/http-versions/): HTTP 프로토콜 스택에서 TLS와 QUIC이 차지하는 위치 정리
</div>

평문 HTTP 패킷은 카페 와이파이 공유기부터 통신사 라우터까지 거치는 모든 중간 장비에서 원문 그대로 읽히고 변조될 수 있다. **HTTPS**는 HTTP 위에 **TLS(Transport Layer Security)** 암호화 계층을 얹어 공용 인터넷 구간에서도 안전하게 데이터를 주고받게 만든 통신 방식이다. 과거에는 SSL이라는 이름을 썼지만 취약점으로 오래전에 폐기되었고 현재 표준은 TLS 1.2와 TLS 1.3이다.

## 1. HTTPS가 지키는 세 가지

TLS는 아래 세 가지 보안 속성을 함께 보장한다.

- **기밀성**: 제삼자가 네트워크 패킷을 가로채도 세션 키 없이는 HTTP 헤더와 본문을 읽을 수 없게 만든다.
- **무결성**: 패킷이 전송 도중 단 1비트라도 바뀌면 인증 태그 검증 단계에서 즉시 탐지하고 연결을 끊는다.
- **인증**: 접속하려는 상대가 가짜 피싱 서버나 **MITM(Man-in-the-Middle)** 공격자가 아니라 실제 해당 도메인의 소유자임을 인증서로 증명한다.

인증이 빠진 암호화는 위험하다. 공격자가 클라이언트와 서버 사이에 끼어들어 양쪽과 각각 암호화 세션을 맺으면, 클라이언트는 자물쇠가 걸려 있다고 믿은 채 공격자에게 비밀번호를 넘기게 된다. 그래서 TLS는 키를 나누기 전에 서버의 신원을 먼저 검증한다.

## 2. 대칭키와 비대칭키를 함께 쓰는 이유

암호화 방식은 크게 두 갈래로 나뉜다.

| 구분 | 키 구조 | 장점 | 한계 |
| --- | --- | --- | --- |
| 대칭키 암호 | 암복호화에 같은 키 1개 사용 | 연산 속도가 매우 빠름 | 처음에 그 비밀키를 안전하게 전달할 방법이 필요 |
| 비대칭키 암호 | 공개키와 개인키 쌍 사용 | 공개키를 드러내도 안전하게 서명 검증과 키 합의 가능 | 대용량 데이터에 쓰기에는 CPU 연산 비용이 큼 |

TLS는 두 방식의 장점만 조합한다. 연결을 시작하는 **핸드셰이크 단계**에서는 비대칭키 암호로 서버 신원을 검증하고 **ECDHE(Elliptic Curve Diffie-Hellman Ephemeral)** 알고리즘으로 양쪽만 아는 임시 대칭 세션 키를 안전하게 만들어 낸다. 키 합의가 끝나면 실제 HTTP 요청과 응답 본문은 빠르고 가벼운 대칭키 암호로 처리한다.

## 3. 인증서와 신뢰 체인

클라이언트가 처음 접속하는 서버의 공개키를 받았을 때, 그 공개키가 진짜 `example.com`의 것인지 확인하는 체계가 X.509 공개키 인증서와 **CA(Certificate Authority)** 신뢰 체인이다.

![Root CA, Intermediate CA, Leaf Certificate로 이어지는 인증서 신뢰 체인과 클라이언트 검증 과정](/assets/images/network/https-and-tls/tls-cert-chain.png)

서버 운영자는 도메인 소유권을 검증받은 뒤 공인 CA로부터 X.509 **Leaf Certificate**를 발급받는다. 인증서 안에는 해당 도메인 목록인 **SAN(Subject Alternative Name)**, 서버의 공개키, 유효 기간, 그리고 이를 보증하는 상위 CA의 전자 서명이 들어 있다.

실무에서는 Root CA 개인키가 노출될 위험을 줄이기 위해 중간에 **Intermediate CA**를 한 단계 이상 둔다. Root CA 인증서는 윈도우, macOS, 리눅스, 크롬 같은 OS와 브라우저에 처음부터 내장되어 있다.

TLS 핸드셰이크에서 서버가 Leaf Certificate와 Intermediate CA 인증서를 함께 보내면 클라이언트는 세 가지를 차례로 확인한다.

1. **도메인과 유효 기간**: 내가 접속하려는 호스트 이름이 인증서의 `SAN`과 일치하고 현재 시각이 유효 기간 안인지 본다.
2. **서명 체인**: Leaf 인증서의 서명을 Intermediate CA 공개키로 풀고 Intermediate CA 인증서의 서명을 OS 신뢰 저장소에 있는 Root CA 공개키로 풀어 신뢰 사슬이 끝까지 이어지는지 검증한다.
3. **개인키 소유 증명**: 공개 인증서 자체는 누구나 복사해 보낼 수 있다. 그래서 서버는 핸드셰이크 대화 전체의 해시값을 자신의 개인키로 서명한 `CertificateVerify` 메시지를 함께 보낸다. 클라이언트가 인증서 안의 공개키로 이 서명을 검증해 통과해야 상대가 진짜 개인키 소유자임이 확정된다.

## 4. TLS 1.2와 TLS 1.3 핸드셰이크

TCP 3-Way Handshake가 끝난 직후 클라이언트와 서버는 TLS 핸드셰이크로 암호 알고리즘과 세션 키를 맞춘다. TLS 1.2와 TLS 1.3의 가장 큰 차이는 왕복 횟수와 보안 강도다.

![TLS 1.2의 2-RTT 핸드셰이크와 TLS 1.3의 1-RTT 핸드셰이크 비교](/assets/images/network/https-and-tls/tls-12-vs-13-handshake.png)

### TLS 1.2의 2-RTT 구조

TLS 1.2에서는 클라이언트가 먼저 `ClientHello`에 지원하는 암호 스위트 목록을 담아 보낸다. 서버는 그중 하나를 골라 `ServerHello`와 인증서, 키 교환용 파라미터를 돌려보낸다. 클라이언트는 이 응답을 받은 뒤에야 비로소 키 교환 값인 `ClientKeyExchange`를 계산해 보내고 양쪽이 `Finished`를 주고받는다. 결국 암호화된 HTTP 요청이 나가기까지 TCP 1 RTT 외에 TLS만으로 **2 RTT**가 더 필요하다.

### TLS 1.3의 1-RTT와 Forward Secrecy

TLS 1.3은 구식 취약 암호를 대거 정리하고 키 교환 알고리즘을 임시 키 기반인 ECDHE 계열로 통일했다. 덕분에 클라이언트는 서버 응답을 기다릴 필요 없이 첫 `ClientHello`를 보낼 때 `X25519` 같은 대표 타원 곡선의 임시 공개키인 **Key Share**를 미리 계산해 함께 실어 보낸다.

서버는 `ClientHello`를 받자마자 자신의 Key Share를 생성해 `ServerHello`로 돌려보내며, 이 시점에 이미 양쪽 모두 핸드셰이크 암호화 키를 유도할 수 있다. 그래서 서버의 `Certificate`, `CertificateVerify`, `Finished` 메시지부터 곧바로 암호화되어 날아간다. 클라이언트는 검증을 마친 뒤 `Finished`와 함께 암호화된 첫 HTTP 요청을 바로 보낸다. TLS 핸드셰이크가 **1 RTT**로 절반 줄어든다.

TLS 1.3의 또 다른 핵심 개선은 **Forward Secrecy**의 강제다. TLS 1.2 시절 일부 설정에서 쓰이던 정적 RSA 키 교환은 서버의 장기 개인키가 훗날 유출되면 공격자가 예전에 녹화해 둔 패킷까지 전부 복호화할 수 있었다. 반면 TLS 1.3은 매 세션마다 일회용 ECDHE 키 쌍을 생성하고 세션이 끝나면 메모리에서 버린다. 나중에 서버 인증서의 개인키가 탈취되어도 과거 트래픽의 세션 키를 역산할 수 없다.

## 5. TLS 레코드 계층과 암호화 범위

핸드셰이크로 세션 키가 만들어지면 이후의 모든 HTTP 데이터는 **TLS 레코드** 단위로 쪼개져 전송된다. 레코드 하나의 최대 페이로드 크기는 16KB다.

![TLS 1.3의 5바이트 평문 레코드 헤더와 AEAD 암호화 페이로드 및 16바이트 인증 태그 구조](/assets/images/network/https-and-tls/tls-record-format.png)

TLS 1.3 레코드 앞의 5바이트 헤더는 평문으로 나가며 뒤따르는 본문과 16바이트 인증 태그는 **AEAD(Authenticated Encryption with Associated Data)** 알고리즘으로 함께 보호된다. 대표 알고리즘은 하드웨어 가속이 빠른 `AES-GCM`과 모바일 CPU에서도 빠른 `ChaCha20-Poly1305`다.

- **5바이트 평문 헤더**: 기존 방화벽과 미들박스 호환성을 유지하기 위해 TLS 1.3에서도 바깥 `Type`은 애플리케이션 데이터를 뜻하는 `0x17`, `Version`은 TLS 1.2 표기인 `0x0303`으로 고정한다. 실제 레코드 유형은 암호화된 `TLSInnerPlaintext` 안쪽의 `Type` 바이트에 숨겨진다.
- **16바이트 인증 태그**: 암호화와 무결성 검증을 한 번에 처리한다. 평문 헤더 5바이트도 연관 데이터로 인증 계산에 포함되므로 공격자가 헤더의 길이나 암호문 중 한 비트만 바꿔도 수신 측 복호화가 즉시 실패한다.

## 6. SNI와 실무에서 마주치는 TLS

### SNI

클라우드 로드밸런서나 웹 서버 한 대는 보통 공인 IP 하나에 수십, 수백 개의 서로 다른 HTTPS 도메인을 함께 올린다. 그런데 TCP 연결이 막 맺어진 직후에는 HTTP의 `Host` 헤더가 아직 암호화되기 전이라 서버는 클라이언트가 어느 도메인에 접속하려는지 알 수 없다. 어떤 인증서를 꺼내야 할지 모르는 딜레마가 생긴다.

이 문제를 풀기 위해 도입한 TLS 확장이 **SNI(Server Name Indication)**다. 클라이언트는 첫 `ClientHello` 메시지에 접속하려는 호스트 이름을 평문으로 적어 보낸다. 서버는 이 SNI 값을 보고 해당 도메인의 인증서를 골라 응답한다.

실무 네트워크 관점에서 SNI는 중요한 의미를 가진다. HTTPS 트래픽의 HTTP 경로, 쿼리, 헤더, 본문은 모두 암호화되지만 **목적지 IP와 포트, 그리고 핸드셰이크 첫 패킷의 SNI 도메인 이름**은 중간 장비에서도 읽을 수 있다. 기업 방화벽이나 투명 프록시가 HTTPS 본문을 복호화하지 않고도 특정 도메인 접속을 허용하거나 차단하는 정책을 적용할 때 바로 이 SNI를 본다. 최근에는 이 평문 도메인 노출마저 없애기 위해 DNS 공개키로 `ClientHello` 내부를 암호화하는 **ECH(Encrypted Client Hello)** 표준이 점차 확산되고 있다.

### mTLS

일반적인 웹 HTTPS는 클라이언트만 서버의 인증서를 검증하는 단방향 인증이다. 사용자가 누구인지는 보통 HTTP 계층의 쿠키나 JWT 토큰으로 확인한다.

반면 사내 마이크로서비스 간 통신이나 제로 트러스트 게이트웨이처럼 접속하는 클라이언트 자체의 신원을 전송 계층에서 강력하게 증명해야 할 때는 **mTLS(Mutual TLS)**를 쓴다. 핸드셰이크 도중 서버가 클라이언트에게도 인증서를 요구하고 클라이언트가 사내 CA로부터 발급받은 클라이언트 인증서와 개인키 서명을 제출해 양쪽 모두를 상호 인증한다.

## 7. 리눅스 확인 명령어

터미널에서 서버가 실제로 어떤 TLS 버전, 암호 스위트, ALPN 프로토콜, 인증서 체인을 내려 주는지 `openssl`로 바로 확인할 수 있다.

```bash
# SNI를 지정해 TLS 1.3 핸드셰이크와 인증서 체인, ALPN 협상 결과 확인
openssl s_client -connect example.com:443 -servername example.com -alpn h2,http/1.1 -brief </dev/null

# 인증서의 발급자, 만료일, SAN 도메인 목록만 추출
openssl s_client -connect example.com:443 -servername example.com 2>/dev/null </dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

`-servername` 옵션이 바로 `ClientHello`에 실리는 SNI 값이다. 같은 IP 뒤에 여러 도메인이 묶여 있는 서버에서는 이 옵션을 빼먹으면 엉뚱한 기본 인증서가 내려오는 현상을 직접 확인할 수 있다.

## 참고 자료

- [RFC 8446 - The Transport Layer Security (TLS) Protocol Version 1.3](https://datatracker.ietf.org/doc/html/rfc8446)
- [RFC 5246 - The Transport Layer Security (TLS) Protocol Version 1.2](https://datatracker.ietf.org/doc/html/rfc5246)
- [RFC 5280 - Internet X.509 Public Key Infrastructure Certificate and CRL Profile](https://datatracker.ietf.org/doc/html/rfc5280)
- [RFC 6066 - Transport Layer Security (TLS) Extensions](https://datatracker.ietf.org/doc/html/rfc6066)

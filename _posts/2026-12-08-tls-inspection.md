---
title: "프록시의 TLS 복호화가 동작하는 원리"
date: 2026-12-08 06:00:00 +0900
permalink: /network/tls-inspection/
excerpt: "SNI Passthrough와 Split-TLS 복호화의 차이, 사내 Root CA 기반 동적 인증서 발급 과정, Certificate Pinning과 mTLS 충돌, Bypass 정책과 사내 CA 키 보안 원칙을 정리한다."
categories: ["네트워크"]
tags: ["TLS", "HTTPS", "프록시", "MITM", "인증서", "SNI", "DLP", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 X.509 인증서 신뢰 체인, TLS 1.3 핸드셰이크, SNI와 프로토콜 식별 원리를 바탕으로 기업 보안 프록시가 HTTPS 본문을 검사하는 구조를 설명한다. 아래 두 글을 먼저 보면 Split-TLS가 성립하는 조건이 훨씬 명확하게 잡힌다.

- [HTTPS와 TLS가 동작하는 원리](/network/https-and-tls/): Root CA 신뢰 체인, `CertificateVerify`, `SNI`, `mTLS` 정리
- [VPN과 네트워크 프로토콜을 구분하는 원리](/network/protocol-identification/): 첫 바이트 시그니처와 DPI로 HTTPS와 VPN 트래픽을 분류하는 과정
</div>

앞선 HTTPS 글에서는 제삼자가 중간에서 TLS 트래픽을 가로채 복호화하려는 MITM 공격이 공인 CA 인증서 검증 때문에 막힌다고 정리했다. 그런데 실무 기업망이나 사내 VPN 출구 프록시, 개발자 디버깅 도구인 `mitmproxy`는 실제로 HTTPS 요청의 URL 경로와 헤더, 업로드 파일 내용까지 읽어 정책 차단과 감사 로그를 남긴다.

이것이 가능한 이유는 **관리되는 단말의 신뢰 저장소**에 사내 Root CA를 미리 심어 프록시가 합법적인 중간자 역할을 수행하는 **TLS 복호화**, 즉 **TLS Inspection** 구조 덕분이다.

## 1. SNI Passthrough와 TLS 복호화의 차이

보안 프록시가 HTTPS 트래픽을 다루는 방식은 크게 두 가지다.

![SNI Passthrough의 종단간 암호화 유지 구조와 TLS Inspection의 Split-TLS 복호화 구조 비교](/assets/images/network/tls-inspection/sni-passthrough-vs-split-tls.png)

**SNI Passthrough**는 종단간 TLS 연결을 그대로 유지한다. 프록시는 첫 `ClientHello` 패킷에서 평문으로 지나가는 `SNI` 호스트 이름만 읽어 허용이나 차단 여부를 결정한 뒤 나머지 암호화 바이트를 원본 서버로 그대로 넘긴다. 도메인 단위 제어는 가능하지만 `api.example.com` 뒤의 경로가 단순 조회인지 고객 정보 대량 다운로드인지 알 수 없다.

반면 **TLS Inspection**은 클라이언트와 프록시 사이, 프록시와 원본 서버 사이에 **두 개의 독립된 TLS 세션**을 따로 맺는 **Split-TLS** 구조다. 프록시 메모리 안에서 암호가 한 번 풀리므로 URL 경로, HTTP 메서드, 요청 헤더, 업로드 파일 본문까지 검사해 민감 정보 유출을 막는 **DLP(Data Loss Prevention)**와 상세 감사 로그를 구현할 수 있다.

| 비교 항목 | SNI Passthrough | TLS Inspection |
| --- | --- | --- |
| TLS 세션 구조 | 클라이언트와 원본 서버 간 1개 종단간 세션 | 클라이언트-프록시, 프록시-원본 2개 분리 세션 |
| 프록시가 보는 정보 | 목적지 IP, 포트, `SNI` 도메인 | URL 경로, 메서드, 헤더, 응답 코드, 본문 전체 |
| 사내 Root CA 배포 | 불필요 | 클라이언트 OS와 런타임에 사전 설치 필수 |
| Certificate Pinning, mTLS | 정상 동작 | 인증서 불일치나 개인키 부재로 충돌 발생 |
| 프록시 CPU와 지연 부담 | 낮음 | 높음, 암복호화와 동적 서명 연산 발생 |

## 2. 사내 Root CA와 Split-TLS 동작 과정

TLS Inspection이 성립하려면 사전 조건이 하나 필요하다. 회사 보안팀이 단말 관리 시스템인 **MDM(Mobile Device Management)**을 통해 직원 노트북과 스마트폰의 OS 신뢰 저장소에 **사내 Root CA 인증서**를 미리 배포해 두어야 한다. 이후 실제 HTTPS 접속이 들어오면 프록시는 아래 순서대로 두 세션을 연결한다.

![클라이언트, Inspection 프록시, 원본 서버 사이의 Split-TLS 동적 인증서 발급 시퀀스](/assets/images/network/tls-inspection/tls-inspection-handshake.png)

1. 클라이언트가 HTTP `CONNECT api.example.com:443` 요청이나 투명 프록시 경로를 통해 `SNI`가 담긴 `ClientHello`를 보낸다.
2. 프록시는 이 패킷을 그대로 넘기지 않고 먼저 원본 서버 `api.example.com`과 정상적인 TLS 핸드셰이크를 시작한다.
3. 원본 서버가 공인 CA 인증서와 `ServerHello`를 돌려주면 프록시가 직접 원본 인증서의 서명 체인, 만료일, 도메인 `SAN`을 검증한다.
4. 원본 검증을 통과하면 프록시는 메모리에서 `SAN: api.example.com`이 적힌 **동적 리프 인증서**를 즉석 생성하고 자신이 보유한 사내 CA 개인키로 서명한다. 매 요청마다 비대칭키 서명을 반복하면 CPU 부하가 크므로 실무 프록시는 발급한 호스트별 인증서를 메모리 캐시에 일정 시간 재사용한다.
5. 프록시가 이 동적 인증서와 `ServerHello`를 클라이언트에 내려준다. 클라이언트 OS는 신뢰 저장소에 들어 있는 사내 Root CA로 서명을 검증하고 통과시키므로 브라우저에 경고 없이 정상 연결이 열린다.
6. 이후 클라이언트가 TLS 세션 1로 보낸 HTTP 요청은 프록시 메모리에서 평문으로 복호화되어 정책 검사와 로그 기록을 거친 뒤, TLS 세션 2로 다시 암호화되어 원본 서버로 전달된다.

## 3. 실무에서 반드시 부딪히는 예외와 충돌

TLS 복호화를 회사 전체 트래픽에 일괄 적용하면 곧바로 여러 애플리케이션이 오류를 뱉으며 멈춘다. 원인은 크게 네 가지다.

### Certificate Pinning

은행 앱, 일부 클라우드 데스크톱 클라이언트, 보안 에이전트는 OS 신뢰 저장소 전체를 믿는 대신 앱 코드 내부에 특정 서버 인증서나 공개키의 해시값을 직접 고정해 둔다. 이를 **Certificate Pinning**이라 부른다. 프록시가 사내 CA로 서명한 동적 인증서를 내려 주면 해시가 일치하지 않으므로 클라이언트가 MITM 공격으로 판단하고 연결을 즉시 끊는다.

### mTLS 충돌

클라이언트 인증서까지 함께 검증하는 mTLS 서버 앞에서는 Split-TLS가 성립할 수 없다. 원본 서버가 프록시에게 클라이언트 인증서와 개인키 서명을 요구해도, 중간에 선 프록시는 클라이언트의 개인키를 보유하고 있지 않아 `CertificateVerify`를 통과시킬 방법이 없기 때문이다.

### 독립 인증서 저장소를 쓰는 개발 도구

브라우저는 대부분 OS 신뢰 저장소를 따르지만 파이썬 `requests`의 `certifi`, Node.js, Java `cacerts`, 일부 컨테이너 이미지 안의 CLI 도구는 OS 저장소 대신 자체 CA 번들만 참조한다. 사내 Root CA를 `SSL_CERT_FILE`이나 `NODE_EXTRA_CA_CERTS` 같은 환경 변수와 런타임 저장소에 따로 추가하지 않으면 사내망에서 `x509: certificate signed by unknown authority` 오류가 터진다.

### 프라이버시와 규제

인터넷 뱅킹, 병원, 급여 포털처럼 개인의 금융과 의료 정보가 오가는 사이트까지 복호화해 프록시 로그에 남기면 개인정보 보호법 위반과 내부자 오남용 위험이 생긴다.

## 4. 운영 아키텍처와 보안 원칙

실무 보안 게이트웨이는 전 구간 복호화 대신 **선택적 복호화와 Bypass 목록**을 결합해 운영한다.

- **Bypass 정책**: 금융과 의료 도메인, 인증서 피닝이 걸린 앱, mTLS 대상 엔드포인트는 복호화 제외 목록에 넣어 **SNI Passthrough**로 그대로 통과시킨다. 반면 외부 클라우드 스토리지, 코드 저장소, 외부 AI 서비스처럼 사내 자산 유출 위험이 큰 구간에는 TLS Inspection을 적용해 파일 업로드와 경로 단위 정책을 집행한다.
- **사내 CA 개인키 격리**: 프록시에 들어 있는 사내 CA 개인키가 탈취되면 공격자가 사내 모든 단말이 신뢰하는 가짜 은행이나 포털 인증서를 마음대로 찍어 낼 수 있다. 그래서 최상위 사내 Root CA 개인키는 오프라인 **HSM(Hardware Security Module)**에 보관하고 프록시에는 짧은 수명을 가진 전용 Intermediate CA 키만 발급해 주기적으로 교체한다.
- **원본 인증서 검증 유지**: 프록시가 원본 서버의 만료되었거나 신뢰할 수 없는 인증서를 무시하고 사내 CA로 재서명해 내려 주면, 클라이언트는 위험한 사이트를 안전한 자물쇠 사이트로 오인하게 된다. 프록시는 원본 검증 실패 시 동적 인증서 발급을 중단하고 즉시 연결을 차단하거나 오류를 전파해야 한다.

## 5. 확인 방법

사내 프록시나 로컬 디버깅 프록시를 경유할 때 실제로 TLS 복호화가 동작하는지는 `openssl s_client`로 내려오는 인증서의 `issuer`를 확인하면 바로 드러난다.

```bash
# 프록시를 거쳐 example.com에 접속했을 때 클라이언트가 받는 인증서의 발급자 확인
openssl s_client -proxy 127.0.0.1:8080 -connect example.com:443 -servername example.com 2>/dev/null </dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

SNI Passthrough 구간이라면 `issuer`에 DigiCert나 Let's Encrypt 같은 공인 CA 이름이 나온다. TLS Inspection 구간이라면 `issuer`가 회사 사내 CA나 `mitmproxy` 같은 프록시 CA 이름으로 바뀌어 표시된다.

## 참고 자료

- [RFC 9110 - HTTP Semantics (CONNECT Method)](https://datatracker.ietf.org/doc/html/rfc9110)
- [RFC 8446 - The Transport Layer Security (TLS) Protocol Version 1.3](https://datatracker.ietf.org/doc/html/rfc8446)
- [RFC 5280 - Internet X.509 Public Key Infrastructure Certificate and CRL Profile](https://datatracker.ietf.org/doc/html/rfc5280)
- [RFC 6066 - Transport Layer Security (TLS) Extensions](https://datatracker.ietf.org/doc/html/rfc6066)

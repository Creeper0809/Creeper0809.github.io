---
title: "DNS가 동작하는 원리"
date: 2026-12-08 03:00:00 +0900
permalink: /network/how-dns-works/
excerpt: "도메인 계층 구조, 재귀 질의와 반복 질의 흐름, 12바이트 DNS 헤더와 UDP 53 및 TCP 53 전환 조건, 주요 레코드와 TTL 캐싱, DoT와 DoH, VPN 환경의 DNS Leak을 정리한다."
categories: ["네트워크"]
tags: ["DNS", "UDP", "TCP", "DoH", "DoT", "네트워크", "리눅스"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 IP 주소, UDP 53과 TCP 53의 차이, TLS 암호화를 바탕으로 도메인 이름 해석 과정을 설명한다. 아래 글을 먼저 보면 전송 계층 선택과 DoT, DoH의 차이를 더 쉽게 이해할 수 있다.

- [IP 주소와 서브넷, CIDR, 라우팅 테이블이 동작하는 원리](/network/ip-subnet-cidr-routing/): IPv4, IPv6 주소 체계 정리
- [TCP와 UDP](/network/tcp-and-udp/): UDP 데이터그램과 TCP 연결 수립의 차이 정리
- [HTTPS와 TLS가 동작하는 원리](/network/https-and-tls/): TLS 암호화와 HTTPS 통신 구조 정리
</div>

브라우저 주소창에 `example.com`을 입력해도 운영체제 커널과 라우터는 영문 도메인 이름만으로는 패킷을 보낼 수 없다. 실제 패킷의 IP 헤더에는 `93.184.216.34` 같은 숫자 IP 주소가 들어가야 한다. 사람이 읽기 쉬운 도메인 이름을 네트워크가 라우팅할 수 있는 IP 주소와 서비스 메타데이터로 바꿔 주는 분산 데이터베이스가 **DNS(Domain Name System)**다.

## 1. 도메인 계층 구조

전 세계 수억 개의 도메인을 중앙 서버 한 곳에 전부 저장하면 병목과 장애를 감당할 수 없다. DNS는 도메인 이름 공간을 오른쪽에서 왼쪽으로 좁혀 들어가는 역트리 구조로 나눠 각 계층에 권한을 위임한다.

우리가 흔히 쓰는 `api.example.com`의 끝에는 원래 루트를 뜻하는 점 하나가 생략되어 있다. 루트까지 포함한 완전한 표기를 **FQDN(Fully Qualified Domain Name)**이라 부르며 `api.example.com.`처럼 적는다.

- **Root**: 트리 최상단인 `.` 영역이다. 전 세계에 `a.root-servers.net`부터 `m.root-servers.net`까지 13개 논리 식별자가 있으며 각 식별자는 애니캐스트로 전 세계 수백 개 인스턴스에 분산되어 있다.
- **TLD(Top-Level Domain)**: `.com`, `.net`, `.org`, `.kr`처럼 최상위 도메인 구역을 관리하며 각 도메인의 권한 네임서버 주소를 알고 있다.
- **Authoritative Name Server**: `example.com`처럼 개별 도메인의 실제 IP와 레코드를 보유하고 최종 정답을 내려 주는 권한 네임서버다.

## 2. 재귀 질의와 반복 질의

애플리케이션이 `example.com`에 접속하려고 하면 운영체제는 먼저 가장 가까운 캐시부터 뒤진다. 브라우저 내부 DNS 캐시, OS DNS 캐시, 로컬 `/etc/hosts` 파일에 결과가 있으면 외부 네트워크를 타지 않고 즉시 IP를 반환한다.

로컬 캐시에 없을 때 비로소 외부 DNS 서버로 질의가 나간다. 이때 클라이언트와 리졸버 사이는 **재귀 질의**, 리졸버와 계층 네임서버 사이는 **반복 질의**로 동작한다.

![클라이언트 재귀 질의와 리졸버의 Root, TLD, Authoritative 반복 질의 흐름](/assets/images/network/how-dns-works/dns-resolution-flow.png)

1. 클라이언트의 **Stub Resolver**가 통신사 DNS나 `8.8.8.8`, `1.1.1.1` 같은 **Recursive Resolver**에게 `example.com`의 최종 IP를 알아 와 달라는 **재귀 질의**를 보낸다.
2. Recursive Resolver는 자체 캐시에 기록이 없으면 먼저 **Root NS**에게 묻는다.
3. Root NS는 `example.com`의 IP 대신 `.com` 구역을 담당하는 **TLD NS**의 주소를 알려 준다.
4. Recursive Resolver가 다시 `.com` TLD NS에게 묻는다.
5. TLD NS는 `example.com`의 실제 레코드를 가진 **Authoritative NS**의 주소를 돌려준다.
6. Recursive Resolver가 Authoritative NS에게 최종 질의를 보낸다.
7. Authoritative NS가 실제 `A` 레코드인 `93.184.216.34`와 유효 시간 TTL을 응답한다.
8. Recursive Resolver는 이 결과를 TTL 동안 캐시에 저장해 두고 클라이언트에게 최종 IP를 돌려준다.

같은 리졸버를 쓰는 다른 사용자가 1초 뒤에 `example.com`을 물으면 2번부터 7번 과정을 건너뛰고 캐시에서 즉시 응답한다. 전 세계 DNS 트래픽의 대부분이 Root 서버까지 가지 않고 리졸버 캐시에서 끝나는 이유다.

## 3. DNS 메시지 헤더와 전송 계층

DNS 패킷은 12바이트 고정 헤더 뒤에 `Question`, `Answer`, `Authority`, `Additional` 네 개의 가변 섹션이 이어지는 구조다.

![RFC 1035 기준 12바이트 DNS 고정 헤더와 4개 가변 섹션 구조](/assets/images/network/how-dns-works/dns-message-header.png)

고정 헤더의 핵심 필드는 아래와 같다.

- `Transaction ID`: 16비트 식별자다. 클라이언트가 여러 DNS 질의를 동시에 보냈을 때 돌아온 응답이 어느 질의에 대한 짝인지 맞추는 데 쓴다.
- `QR`: `0`이면 질의, `1`이면 응답을 뜻한다.
- `AA`: 응답이 캐시에서 나온 값인지, 해당 도메인의 **Authoritative NS**가 직접 준 정답인지 표시한다.
- `TC`: 응답 크기가 UDP 한계를 넘어 중간에 잘렸음을 알리는 Truncated 플래그다.
- `RD`, `RA`: 클라이언트가 재귀 질의를 요청하면 `RD`를 `1`로 켜고 서버가 재귀 질의를 지원하면 `RA`를 `1`로 응답한다.
- `RCODE`: 처리 결과 코드다. 정상 응답은 `NOERROR`, 존재하지 않는 도메인은 `NXDOMAIN`, 네임서버 내부 오류는 `SERVFAIL`로 돌아온다.

### UDP 53과 TCP 53을 나눠 쓰는 이유

DNS는 기본적으로 **UDP 53** 포트를 쓴다. 일반적인 도메인 조회는 짧은 요청과 응답 한 쌍으로 끝나므로 TCP 3-Way Handshake 왕복을 생략하는 편이 훨씬 빠르고 네임서버의 연결 상태 유지 부담도 작다.

하지만 UDP만으로는 부족한 상황이 두 가지 있다.

- **응답 크기 초과와 `TC` 폴백**: 초기 RFC 1035는 UDP DNS 패킷 최대 크기를 512바이트로 제한했다. 이후 `Additional` 섹션에 `OPT` 레코드를 넣는 **EDNS0(Extension Mechanisms for DNS)** 확장으로 UDP 허용 크기를 보통 1232바이트 이상으로 늘렸지만 DNSSEC 서명이나 많은 레코드가 붙으면 이마저 넘길 수 있다. 이때 서버는 헤더의 `TC` 비트를 `1`로 세워 응답을 보내고 클라이언트는 즉시 **TCP 53**으로 연결해 전체 응답을 다시 받아 온다.
- **존 전송**: 주 네임서버와 보조 네임서버 사이에 도메인 구역 데이터 전체를 복제하는 `AXFR` 작업은 데이터 크기가 크고 신뢰성이 필요해 TCP 53을 쓴다.

## 4. 주요 레코드와 TTL 캐싱

DNS는 IPv4 주소만 저장하는 전화번호부를 넘어 메일 라우팅, 소유권 검증, HTTP/3 서비스 파라미터까지 다양한 **리소스 레코드**를 담는다.

| 레코드 | 역할 | 예시 |
| --- | --- | --- |
| `A` | 도메인을 32비트 IPv4 주소로 매핑 | `example.com -> 93.184.216.34` |
| `AAAA` | 도메인을 128비트 IPv6 주소로 매핑 | `example.com -> 2606:2800:220:1:...` |
| `CNAME` | 한 도메인을 다른 도메인 이름의 별칭으로 지정 | `www.example.com -> example.com` |
| `NS` | 해당 도메인 구역을 관리하는 권한 네임서버 지정 | `example.com -> ns1.example.com` |
| `MX` | 메일 수신 서버 주소와 우선순위 지정 | `10 mail.example.com` |
| `TXT` | 임의 텍스트 저장, 도메인 소유권 검증과 SPF, DKIM 메일 인증 | `v=spf1 include:_spf...` |
| `PTR` | IP 주소에서 도메인 이름을 역방향 조회 | `34.216.184.93.in-addr.arpa` |
| `HTTPS` | HTTP/3 `h3` 지원 여부와 ECH 공개키, 접속 IP 힌트 제공 | `1 . alpn="h3,h2"` |

실무에서 자주 마주치는 제약이 `CNAME` 규칙이다. `CNAME` 레코드는 같은 이름에 `NS`나 `SOA` 같은 다른 레코드와 공존할 수 없다. 그래서 루트 도메인인 `example.com` 자체에는 표준 `CNAME`을 둘 수 없어 대신 DNS 제공사의 `ALIAS` 기능이나 RFC 9460의 `HTTPS` 레코드를 사용한다.

모든 응답 레코드에는 초 단위 캐시 유효 시간인 **TTL(Time To Live)**이 붙는다. TTL을 3600초처럼 길게 잡으면 조회 속도가 빨라지고 네임서버 부하가 줄어드는 대신 서버 IP를 이전하거나 장애 조치할 때 변경이 전 세계에 퍼지기까지 오래 기다려야 한다. 서버 이전을 앞두고 작업 하루 전쯤 TTL을 60초로 미리 낮춰 두었다가 이전이 끝난 뒤 다시 높이는 것이 실무의 정석 절차다. 존재하지 않는 도메인 응답인 `NXDOMAIN` 역시 일정 시간 캐시되는 **Negative Caching**이 동작하므로, 새 도메인을 등록하기 전에 미리 조회해 두면 등록 직후에도 한동안 실패 응답이 캐시에서 돌아올 수 있다.

## 5. DNS 암호화와 실무 이슈

### DoT와 DoH

전통적인 UDP 53과 TCP 53 DNS 질의는 평문으로 오간다. HTTPS로 웹 본문을 암호화해도 DNS 조회가 평문이면 공유기나 통신사가 사용자가 어느 도메인에 접속하는지 전부 기록하고 가짜 IP로 응답을 변조할 수 있다. 이 약점을 보완하기 위해 두 가지 암호화 표준이 쓰인다.

- **DoT(DNS over TLS)**: 전용 포트 `TCP 853` 위에서 TLS 터널을 맺고 기존 DNS 바이너리 메시지를 암호화해 주고받는다. 포트가 명확히 분리되어 있어 사내 네트워크 관리자가 정책적으로 허용하거나 모니터링하기 쉽다.
- **DoH(DNS over HTTPS)**: 일반 웹 트래픽과 동일한 `HTTPS 443` 포트로 DNS 질의를 HTTP 요청 본문에 실어 보낸다. 방화벽이 853 포트를 막아 둔 환경에서도 통과하지만 기업 보안 관점에서는 일반 HTTPS 트래픽과 섞여 사내 DNS 필터링을 우회할 수 있다는 양면성이 있다.

### VPN 환경의 DNS Leak

사내 VPN을 켜서 모든 IP 트래픽을 암호화 터널로 돌렸더라도 OS의 DNS 리졸버 설정이 여전히 카페 공유기나 통신사 DNS로 남아 있으면 문제가 생긴다. 실제 웹 패킷은 `tun0` 터널로 안전하게 나가는데 도메인 조회 패킷만 물리 인터페이스 `eth0`을 통해 외부 통신사 DNS로 새어 나가는 현상을 **DNS Leak**이라 부른다.

이 경우 외부 망에서 사용자의 접속 도메인 이력이 그대로 노출될 뿐 아니라, 사내 전용 도메인인 `jira.internal` 같은 이름도 공용 DNS가 해석하지 못해 접속이 실패한다. 그래서 VPN 클라이언트는 터널을 올릴 때 라우팅 테이블뿐 아니라 OS의 DNS 서버 설정도 사내 DNS 주소로 함께 교체하고 터널을 내릴 때 원복한다.

## 6. 리눅스 확인 명령어

리눅스에서는 `dig` 명령어로 DNS 헤더 플래그, TTL, 전체 계층 위임 경로까지 정확하게 확인할 수 있다.

```bash
# A 레코드 조회와 헤더 플래그(aa, rd, ra, tc), 남은 TTL 확인
dig example.com A

# Root -> TLD -> Authoritative 전체 반복 질의 과정을 직접 추적
dig +trace example.com

# HTTP/3 ALPN과 서비스 바인딩을 담은 HTTPS 레코드 조회
dig cloudflare.com HTTPS +short

# systemd-resolved 환경에서 현재 인터페이스별 DNS 설정 확인
resolvectl status
```

`dig` 결과 상단의 `flags: qr rd ra` 줄에서 앞선 12바이트 헤더의 비트가 실제로 어떻게 켜졌는지 확인할 수 있으며 `ANSWER SECTION` 두 번째 열의 숫자가 현재 캐시에 남아 있는 TTL 초 단위 값이다.

## 참고 자료

- [RFC 1035 - Domain Names - Implementation and Specification](https://datatracker.ietf.org/doc/html/rfc1035)
- [RFC 6891 - Extension Mechanisms for DNS (EDNS(0))](https://datatracker.ietf.org/doc/html/rfc6891)
- [RFC 7858 - Specification for DNS over Transport Layer Security (TLS)](https://datatracker.ietf.org/doc/html/rfc7858)
- [RFC 8484 - DNS Queries over HTTPS (DoH)](https://datatracker.ietf.org/doc/html/rfc8484)
- [RFC 9460 - Service Binding and Parameter Specification via the DNS (SVCB and HTTPS)](https://datatracker.ietf.org/doc/html/rfc9460)

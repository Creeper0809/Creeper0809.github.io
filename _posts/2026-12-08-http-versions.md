---
title: "HTTP/1.1, HTTP/2, HTTP/3: 프레이밍, HOL Blocking, QUIC으로 이어진 진화"
date: 2026-12-08 01:00:00 +0900
permalink: /network/http-versions/
excerpt: "HTTP/1.1의 텍스트 프레이밍과 L7 HOL Blocking, HTTP/2의 바이너리 멀티플렉싱과 HPACK 및 TCP HOL Blocking, HTTP/3과 QUIC의 독립 스트림, 1-RTT 핸드셰이크, Connection Migration을 정리한다."
categories: ["네트워크"]
tags: ["HTTP", "HTTP2", "HTTP3", "QUIC", "TCP", "UDP", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 TCP 바이트 스트림, 3-Way Handshake, Slow Start, UDP 데이터그램의 차이를 바탕으로 HTTP 버전별 진화를 설명한다. 아래 글을 먼저 보면 HTTP/2의 한계와 HTTP/3이 UDP를 선택한 이유가 훨씬 선명하게 연결된다.

- [TCP와 UDP: 포트, 핸드셰이크, 스트림, 흐름 제어와 연결 종료](/network/tcp-and-udp/): L4 헤더 구조, 4-Tuple, 바이트 스트림 프레이밍, 흐름 제어와 혼잡 제어 정리
- [IP 주소와 서브넷, CIDR, 라우팅 테이블이 동작하는 원리](/network/ip-subnet-cidr-routing/): IPv4 주소 구조와 라우팅 테이블의 경로 선택 원리
</div>

브라우저가 웹 페이지 하나를 열 때 HTML 문서만 받아 끝나는 경우는 드물다. 자바스크립트, 스타일시트, 폰트, 이미지, API 응답까지 수십 개의 리소스를 동시에 내려받는다. HTTP/1.1에서 HTTP/2, 그리고 HTTP/3으로 이어진 진화는 이 수많은 요청을 **얼마나 적은 지연과 낭비로 안전하게 실어 나를 것인가**라는 질문에 대한 답이다.

메서드와 상태 코드, 헤더 같은 HTTP의 의미 체계는 버전이 올라가도 그대로 유지된다. 달라진 것은 그 메시지를 직렬화하는 프레이밍 방식과 아래에 깔린 전송 계층이다.

## 1. 프로토콜 스택의 변화

세 버전이 사용하는 프로토콜 스택을 나란히 놓으면 진화의 큰 흐름이 한눈에 들어온다.

![HTTP/1.1, HTTP/2, HTTP/3 프로토콜 스택 진화 비교](/assets/images/network/http-versions/http-stack-evolution.png)

HTTP/1.1에서 HTTP/2로 넘어갈 때는 아래의 TCP와 TLS를 그대로 둔 채 L7 프레이밍을 텍스트에서 바이너리 멀티플렉싱으로 바꿨다. 반면 HTTP/3에서는 TCP 자체의 구조적 제약을 깨기 위해 전송 계층을 UDP 위의 QUIC으로 갈아 끼우고 TLS 1.3을 전송 계층 안으로 통합했다.

## 2. HTTP/1.1

HTTP/1.1은 오랜 기간 웹의 표준으로 쓰인 텍스트 기반 프로토콜이다. 사람이 그대로 읽을 수 있는 ASCII 문자열로 요청과 응답을 주고받는다.

```http
GET /api/orders HTTP/1.1
Host: api.example.com
User-Agent: curl/8.7.1
Accept: application/json
Connection: keep-alive

```

### 텍스트 프레이밍과 Keep-Alive

앞선 TCP 글에서 정리했듯 TCP는 경계 없는 연속 바이트 스트림이다. HTTP/1.1은 스트림 안에서 메시지의 끝을 구분하기 위해 헤더 끝에 빈 줄인 `\r\n\r\n`을 넣고 본문 길이는 `Content-Length` 헤더로 알린다. 스트리밍 응답처럼 전체 크기를 미리 알 수 없을 때는 `Transfer-Encoding: chunked`를 써서 조각마다 16진수 길이를 앞에 붙여 보낸다.

초기 HTTP/1.0은 요청 하나가 끝날 때마다 TCP 연결을 닫았다. 새 요청마다 TCP 3-Way Handshake와 TLS 협상, 그리고 TCP Slow Start를 바닥부터 다시 거쳐야 하므로 지연이 컸다. HTTP/1.1은 **지속 연결**인 Keep-Alive를 기본값으로 채택해 한 번 열어 둔 TCP 연결과 이미 커진 혼잡 윈도우 `cwnd`를 다음 요청에서도 그대로 재사용한다.

### L7 HOL Blocking과 헤더 중복

지속 연결로 연결 수립 비용은 줄었지만 HTTP/1.1에는 구조적인 병목이 남았다. 같은 TCP 연결에서 앞선 요청의 응답이 완전히 끝날 때까지 뒤따르는 요청이 대기해야 하는 **HOL(Head-of-Line) Blocking**이다.

응답을 기다리지 않고 요청을 연달아 보내는 Pipelining도 명세에 포함됐지만 서버가 요청 순서 그대로 응답을 돌려줘야 했다. 첫 번째 요청이 데이터베이스 조회로 1초 걸리면 10밀리초 만에 끝난 두 번째 응답도 뒤에서 1초를 기다려야 했고 중간 프록시 구현체와의 호환성 문제까지 겹쳐 현대 브라우저에서는 비활성화됐다.

결국 브라우저는 동시성을 확보하기 위해 **도메인당 TCP 연결을 최대 6개씩** 병렬로 여는 우회책을 썼다. 개발자들도 정적 자산을 여러 서브도메인으로 분산하는 도메인 샤딩이나 이미지 스프라이트를 동원해 연결 수 제한을 피했다. 여기에 매 요청마다 긴 쿠키와 `User-Agent`, `Accept` 문자열 헤더를 압축 없이 평문으로 반복 전송하는 대역폭 낭비도 컸다.

## 3. HTTP/2

HTTP/2는 HTTP/1.1의 의미 체계를 유지하면서 **단일 TCP 연결**의 효율을 극한까지 끌어올리기 위해 설계됐다.

### 바이너리 프레이밍과 멀티플렉싱

HTTP/2는 요청과 응답을 줄바꿈 텍스트 대신 고정 9바이트 헤더를 가진 **바이너리 프레임**으로 쪼갠다.

```text
+-----------------------------------------------+
|                 Length (24)                   |
+---------------+---------------+---------------+
|   Type (8)    |   Flags (8)   |
+-+-------------+---------------+-------------------------------+
|R|                 Stream Identifier (31)                      |
+=+=============================================================+
|                   Frame Payload (0...)                      ...
+---------------------------------------------------------------+
```

프레임 종류에는 헤더를 나르는 `HEADERS`, 본문을 나르는 `DATA`, 설정 교환용 `SETTINGS`, 스트림 단위 흐름 제어용 `WINDOW_UPDATE`, 강제 취소용 `RST_STREAM` 등이 있다.

핵심은 모든 프레임 헤더에 들어가는 31비트 `Stream Identifier`다. 하나의 요청과 응답 쌍이 고유한 스트림 번호를 가지므로 클라이언트와 서버는 여러 스트림의 `HEADERS`와 `DATA` 프레임을 하나의 TCP 연결 위에 뒤섞어 보낼 수 있다. 수신 측은 프레임 헤더의 스트림 번호를 보고 각 요청별로 다시 조립한다. 이 **멀티플렉싱** 덕분에 브라우저는 도메인당 TCP 연결을 6개씩 열 필요가 없어졌고 애플리케이션 계층의 HOL Blocking이 해소됐다.

### HPACK 헤더 압축과 ALPN

HTTP/2는 중복 헤더 낭비를 줄이기 위해 **HPACK** 압축을 도입했다. 자주 쓰이는 `:method: GET`이나 `:scheme: https` 같은 헤더는 미리 정해진 **정적 테이블** 인덱스로 치환하고 같은 연결에서 반복되는 커스텀 헤더와 쿠키는 양쪽이 공유하는 **동적 테이블**에 등록해 다음 요청부터 짧은 번호만 보낸다. 문자열 자체도 허프만 코딩으로 압축한다.

실무에서 HTTP/2는 대부분 HTTPS 위에서 동작한다. TLS 핸드셰이크 도중 **ALPN(Application-Layer Protocol Negotiation)** 확장을 통해 클라이언트가 `h2` 지원을 알리고 서버가 이를 수락하면 추가 왕복 없이 바로 HTTP/2 프레임을 주고받는다.

### 남아 있는 병목, TCP HOL Blocking

HTTP/2가 L7의 순서 대기는 없앴지만 아래에 깔린 TCP 연결 자체의 성질까지는 바꾸지 못했다. 세 버전에서 패킷이나 요청 하나가 막힐 때 어떤 차이가 벌어지는지 비교해 보면 원인이 바로 보인다.

![HTTP/1.1의 L7 HOL Blocking, HTTP/2의 TCP HOL Blocking, HTTP/3의 독립 스트림 비교](/assets/images/network/http-versions/http-hol-blocking.png)

HTTP/2에서는 스트림 1, 2, 3의 프레임이 하나의 TCP 바이트 스트림 안에 섞여 전송된다. 이때 스트림 1번 데이터를 담은 TCP 세그먼트 하나가 네트워크 중간에서 유실되면 수신 측 커널은 순번이 빠진 상태를 감지한다. 뒤따라 정상 도착한 스트림 2번과 3번의 세그먼트도 커널 TCP 수신 버퍼에 갇힌 채 스트림 1번이 재전송될 때까지 HTTP/2 계층으로 올라가지 못한다.

스트림끼리는 논리적으로 독립되어 있는데 전송 계층이 하나의 순차 바이트 스트림이라 **모든 스트림이 동시에 멈추는 TCP HOL Blocking**이 발생한다. 패킷 유실률이 1~2%만 넘어가도 연결을 6개로 나눠 쓰는 HTTP/1.1보다 단일 TCP 연결에 모든 요청을 태운 HTTP/2의 체감 속도가 떨어지는 역전 현상이 생기는 이유다.

## 4. HTTP/3과 QUIC

TCP의 HOL Blocking을 근본적으로 없애려면 전송 계층 자체가 여러 스트림을 따로 인지하고 독립적으로 재전송해야 한다. 하지만 TCP는 운영체제 커널 안에 깊게 박혀 있고 전 세계 라우터와 방화벽, NAT 장비들이 기존 TCP 헤더 모양을 전제로 동작한다. TCP 자체를 뜯어고쳐 전 세계에 배포하는 일은 현실적으로 불가능에 가까웠다.

그래서 선택한 해법이 기존 네트워크 장비가 막지 않고 통과시키는 **UDP 위에 새로운 전송 프로토콜인 QUIC**을 유저스페이스로 구현하고 그 위에 HTTP/3을 올리는 구조다.

### 독립 스트림과 QPACK

QUIC은 연결 하나 안에 여러 개의 독립된 스트림을 전송 계층 수준에서 직접 관리한다. 앞선 그림의 맨 아래처럼 스트림 1번 패킷이 유실되어도 QUIC은 스트림 1번만 재전송을 기다리고 이미 도착한 스트림 2번과 3번 데이터는 즉시 HTTP/3 애플리케이션으로 넘긴다. TCP 계층에서 발생하던 HOL Blocking까지 완전히 해소된다.

헤더 압축도 HTTP/2의 HPACK 대신 **QPACK**으로 교체됐다. HPACK은 모든 프레임이 보낸 순서대로 도착한다는 TCP의 보장을 전제로 동적 테이블을 순차 갱신한다. 패킷이 순서와 무관하게 도착하는 QUIC에 HPACK을 그대로 얹으면 동적 테이블 동기화 때문에 또 다른 HOL Blocking이 생긴다. QPACK은 전용 단방향 스트림으로 테이블 갱신을 분리해 비순서 전달 환경에서도 안전하게 헤더를 압축한다.

### 1-RTT와 0-RTT 핸드셰이크

QUIC은 TLS 1.3 암호화 계층을 외부에 따로 얹는 대신 프로토콜 핵심부에 통합했다. 이 통합 덕분에 연결 수립에 걸리는 왕복 횟수가 줄어든다.

![TCP와 TLS 1.3의 2-RTT 핸드셰이크와 QUIC 1-RTT 및 0-RTT 핸드셰이크 비교](/assets/images/network/http-versions/http-handshake-rtt.png)

- **TCP + TLS 1.3**: TCP 3-Way Handshake로 1 RTT를 쓰고 이어서 TLS 1.3 키 교환에 1 RTT를 쓴 뒤 **2 RTT**가 지나야 첫 HTTP 요청을 보낼 수 있다.
- **QUIC 1-RTT**: 첫 `Initial` 패킷 안에 QUIC 전송 파라미터와 TLS `ClientHello`를 함께 실어 보낸다. 서버 응답 한 번으로 전송 연결과 암호화 키 수립이 동시에 끝나므로 **1 RTT** 만에 HTTP/3 요청이 나간다.
- **QUIC 0-RTT**: 이전에 접속해 세션 티켓을 받아 둔 서버에 다시 붙을 때는 핸드셰이크 응답을 기다리지 않고 첫 패킷에 암호화된 HTTP/3 요청을 바로 실어 보낸다. 다만 0-RTT 패킷은 네트워크 공격자가 그대로 복사해 다시 쏘는 재전송 공격에 취약하므로 결제나 상태 변경 요청 대신 멱등한 `GET` 조회에만 제한적으로 허용한다.

또한 QUIC은 페이로드뿐 아니라 패킷 번호와 제어 프레임 같은 전송 계층 메타데이터 대부분까지 암호화한다. 중간 네트워크 장비가 전송 헤더를 임의로 조작하거나 고착화하는 문제를 원천적으로 줄이기 위해서다.

### Connection Migration

TCP 연결은 `(출발지 IP, 출발지 포트, 목적지 IP, 목적지 포트)` 4-Tuple로 식별된다. 스마트폰으로 동영상을 보거나 API 요청을 주고받다가 집 와이파이 범위를 벗어나 LTE나 5G로 바뀌면 단말의 출발지 IP가 바뀐다. 커널은 이를 기존 연결과 다른 패킷으로 판단하므로 TCP 연결이 끊어지고 3-Way Handshake와 TLS를 처음부터 다시 맺어야 한다.

QUIC은 4-Tuple 대신 패킷 헤더에 실리는 **CID(Connection ID)**로 세션을 식별한다. 네트워크 인터페이스가 바뀌어 출발지 IP나 NAT 매핑 포트가 달라져도 같은 CID를 유지하므로 진행 중이던 다운로드나 스트림이 끊기지 않고 이어진다.

### 도입 경로와 운영 시 고려 사항

HTTP/3은 UDP `443` 포트를 사용한다. 클라이언트가 처음부터 서버의 HTTP/3 지원 여부를 알 수 없으므로 보통 첫 접속은 TCP `443`으로 HTTP/2를 맺는다. 이때 서버가 응답 헤더에 `Alt-Svc: h3=":443"; ma=86400`을 내려 주거나 DNS 조회 단계에서 `HTTPS` 레코드를 통해 `h3` 지원을 알리면, 브라우저는 다음 요청부터 UDP `443`으로 QUIC 연결을 시도한다.

실무 운영에서는 두 가지를 함께 점검해야 한다. 첫째, 일부 사내 방화벽이나 공용 와이파이는 UDP `443` 트래픽을 차단하거나 속도 제한을 건다. 브라우저는 QUIC 연결이 지연되면 TCP 기반 HTTP/2로 자동 폴백하므로 서버는 HTTP/3을 켜더라도 HTTP/2를 함께 유지해야 한다. 둘째, TCP는 오랜 기간 NIC 하드웨어 오프로드와 커널 최적화가 누적되어 있지만 QUIC은 유저스페이스 암호화와 패킷별 처리 비용이 상대적으로 크다. 대규모 트래픽을 처리하는 프록시나 엣지 서버에서는 리눅스 UDP **GSO(Generic Segmentation Offload)**와 **GRO(Generic Receive Offload)**를 활성화해 시스템 콜과 CPU 오버헤드를 낮춘다.

## 5. 버전별 핵심 비교

| 비교 항목 | HTTP/1.1 | HTTP/2 | HTTP/3 |
| --- | --- | --- | --- |
| 전송 계층 | TCP | TCP | QUIC, UDP 기반 |
| 메시지 형식 | 평문 텍스트 | 바이너리 프레임 | 바이너리 프레임 |
| 동시 요청 처리 | 연결당 순차 처리, 도메인당 다중 연결 | 단일 TCP 연결 멀티플렉싱 | 단일 QUIC 연결 독립 스트림 |
| HOL Blocking | L7과 TCP 모두 발생 | TCP 계층에서 발생 | 스트림 단위 독립 복구로 해소 |
| 헤더 압축 | 평문 반복 전송 | HPACK | QPACK |
| 암호화 | 선택 사항, TLS 별도 계층 | 실무상 TLS + ALPN 필수 | TLS 1.3 프로토콜 내장 필수 |
| 초기 연결 지연 | TCP + TLS 1.3 기준 2 RTT | TCP + TLS 1.3 기준 2 RTT | 신규 1 RTT, 재연결 0-RTT |
| 네트워크 전환 | IP 변경 시 연결 끊김 | IP 변경 시 연결 끊김 | CID 기반 Connection Migration |

## 6. 실무 확인 명령어

터미널에서 서버가 어떤 HTTP 버전을 지원하고 `Alt-Svc` 헤더로 HTTP/3을 광고하는지 `curl`로 바로 확인할 수 있다.

```bash
# HTTP/2 응답과 Alt-Svc 헤더 확인
curl -sI --http2 https://cloudflare.com | grep -iE "^HTTP/|^alt-svc:"

# HTTP/3 지원 curl 빌드에서 UDP 443으로 직접 접속 테스트
curl -sI --http3-only https://cloudflare.com | head -n 5
```

응답 헤더에 `alt-svc: h3=":443"`이 내려오면 해당 서버가 HTTP/3 진입점을 열고 있다는 뜻이다. 크롬 개발자 도구의 Network 탭에서 `Protocol` 열을 켜면 각 리소스가 `http/1.1`, `h2`, `h3` 중 어떤 프로토콜로 내려왔는지 한눈에 볼 수 있다.

## 참고 자료

- [RFC 9112 - HTTP/1.1](https://datatracker.ietf.org/doc/html/rfc9112)
- [RFC 9113 - HTTP/2](https://datatracker.ietf.org/doc/html/rfc9113)
- [RFC 9114 - HTTP/3](https://datatracker.ietf.org/doc/html/rfc9114)
- [RFC 9000 - QUIC: A UDP-Based Multiplexed and Secure Transport](https://datatracker.ietf.org/doc/html/rfc9000)
- [RFC 7541 - HPACK: Header Compression for HTTP/2](https://datatracker.ietf.org/doc/html/rfc7541)
- [RFC 9204 - QPACK: Field Compression for HTTP/3](https://datatracker.ietf.org/doc/html/rfc9204)

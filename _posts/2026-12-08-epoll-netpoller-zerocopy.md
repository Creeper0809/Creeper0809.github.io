---
title: "리눅스 epoll과 Go netpoller, Zero-Copy가 동작하는 원리"
date: 2026-12-08 07:00:00 +0900
permalink: /network/epoll-netpoller-zerocopy/
excerpt: "C10K 문제와 select, poll, epoll의 구조적 차이, Go 런타임의 netpoller와 M:N 스케줄러가 수만 개 소켓을 다루는 원리, 프록시 중계의 read/write 복사와 Zero-Copy splice, sendfile을 정리한다."
categories: ["네트워크"]
tags: ["epoll", "Go", "netpoller", "Zero-Copy", "splice", "리눅스", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 TCP 소켓과 파일 디스크립터, 커널과 유저스페이스 경계 개념을 바탕으로 고성능 네트워크 서버의 I/O 모델을 설명한다. 아래 글을 먼저 보면 소켓 버퍼와 중계 구조가 더 또렷하게 잡힌다.

- [TCP와 UDP](/network/tcp-and-udp/): 소켓 수신 버퍼, 송신 버퍼, `FD`와 연결 상태 정리
- [VPN이란 무엇인가](/network/what-is-vpn/): 유저스페이스와 커널 스페이스 경계를 넘는 패킷 처리 구조
</div>

프록시 게이트웨이나 API 서버가 동시 접속자 100명을 받을 때는 대부분의 I/O 모델이 무리 없이 버틴다. 하지만 동시 연결이 1만 개, 10만 개로 늘어나면 소켓을 감시하는 커널 메커니즘과 메모리 복사 횟수가 곧바로 서버의 처리량 한계를 결정한다.

## 1. C10K 문제와 I/O 멀티플렉싱

가장 직관적인 서버 구조는 연결이 하나 들어올 때마다 OS 스레드를 하나 새로 만들어 블로킹 `read()`를 호출하는 방식이다. 구현은 단순하지만 동시 연결 1만 개를 넘기는 **C10K** 구간에서 두 가지 벽에 부딪힌다.

- **메모리 고갈**: 리눅스 OS 스레드 하나는 기본 스택 크기만 수 메가바이트 단위다. 스레드 1만 개만 띄워도 실제 요청 데이터가 없는 유휴 연결을 유지하는 데에만 수십 기가바이트의 가상 메모리와 커널 자료구조가 소모된다.
- **컨텍스트 스위칭 비용**: CPU 코어는 8개나 16개뿐인데 수만 개 스레드가 깨어나고 잠들기를 반복하면 레지스터 저장과 복원, CPU L1 및 L2 캐시 오염 때문에 정작 패킷 처리에 쓸 CPU 시간이 사라진다.

이 한계를 돌파하기 위해 소수의 스레드가 수만 개의 논블로킹 소켓을 한꺼번에 감시하고 실제 데이터가 도착한 소켓만 골라 처리하는 **I/O 멀티플렉싱**이 표준이 되었다.

## 2. select, poll, epoll의 구조적 차이

리눅스 I/O 멀티플렉싱은 `select`에서 `poll`, 그리고 `epoll`로 진화했다. 세 시스템 콜의 핵심 차이는 감시 목록을 **커널에 보관하는지 여부**와 준비된 소켓을 찾는 **탐색 복잡도**다.

| 비교 항목 | `select` | `poll` | `epoll` |
| --- | --- | --- | --- |
| 감시 가능 FD 수 | 기본 1024개 제한 | 제한 없음 | 제한 없음 |
| 감시 목록 전달 | 호출마다 전체 비트맵을 커널로 복사 | 호출마다 전체 구조체 배열 복사 | `epoll_ctl`로 커널 RB-Tree에 1회 등록 |
| 준비된 FD 탐색 | 전체 FD를 선형 순회 `O(N)` | 전체 FD를 선형 순회 `O(N)` | 이벤트 발생 FD만 Ready List로 `O(1)` 반환 |
| 대규모 유휴 연결 성능 | 연결 수 증가 시 급격히 저하 | 연결 수 증가 시 급격히 저하 | 활성 이벤트 수에만 비례해 안정적 |

`epoll`은 세 함수로 동작한다. `epoll_create1`로 커널 안에 감시 인스턴스를 만들고 `epoll_ctl`로 관심 있는 소켓 FD를 레드-블랙 트리에 등록한다. 이후 NIC 인터럽트로 특정 소켓에 데이터가 도착하면 커널 콜백이 해당 FD를 **Ready List** 연결 리스트에 곧바로 꽂아 둔다. 애플리케이션이 `epoll_wait`를 호출하면 커널은 전체 10만 개 소켓을 훑을 필요 없이 Ready List에 올라온 소켓 몇 개만 즉시 꺼내 준다.

### Level-Triggered와 Edge-Triggered

`epoll`에는 알림 방식이 두 가지 있다.

- **LT(Level-Triggered)**: 소켓 수신 버퍼에 아직 읽지 않은 데이터가 남아 있는 동안 `epoll_wait`를 호출할 때마다 계속 이벤트를 알려 준다. 기본 모드이며 구현 실수가 적다.
- **ET(Edge-Triggered)**: 버퍼가 비어 있다가 새 데이터가 들어오는 것처럼 **상태가 변하는 순간 딱 한 번**만 알린다. 불필요한 중복 깨어남을 줄여 고성능에 유리하지만 애플리케이션이 반드시 논블로킹 소켓에서 `EAGAIN`이 반환될 때까지 버퍼를 끝까지 비워야 한다.

## 3. Go netpoller가 epoll을 감추는 방식

C나 Rust로 `epoll` 기반 이벤트 루프를 직접 짜면 콜백과 상태 머신이 복잡하게 얽힌다. 반면 Go로 TCP 서버나 프록시를 작성할 때는 연결마다 `go handleConn(conn)`으로 고루틴을 띄우고 안에서 평범한 동기식 `conn.Read(buf)`를 호출한다. 그런데도 Go 서버는 OS 스레드 모델처럼 무너지지 않고 수십만 동시 연결을 버틴다. 비밀은 Go 런타임 안에 내장된 **netpoller**다.

![유저스페이스 Go 고루틴, M:N 스케줄러, netpoller와 커널 스페이스 Linux epoll 연동 구조](/assets/images/network/epoll-netpoller-zerocopy/epoll-and-go-netpoller.png)

1. Go의 `net` 패키지가 소켓을 열면 내부적으로 `O_NONBLOCK` 플래그를 켜고 리눅스 `epoll` 인스턴스에 `EPOLLET` 모드로 등록한다.
2. 고루틴 `G1`이 `conn.Read()`를 호출했을 때 소켓에 아직 도착한 데이터가 없으면 커널은 즉시 `EAGAIN` 오류를 돌려준다.
3. 이때 Go 런타임은 OS 스레드 `M`을 멈춰 세우는 대신 고루틴 `G1`만 `gopark` 상태로 잠시 재워 둔다. 풀려난 OS 스레드 `M`은 즉시 스케줄러의 실행 큐에서 다른 고루틴 `G2`를 꺼내 실행한다.
4. 잠시 뒤 네트워크 패킷이 도착해 커널이 `fd 10`을 `epoll` Ready List에 올리면 Go 런타임의 `netpoller`가 `epoll_wait()`로 이벤트를 수거해 `G1`을 다시 실행 큐에 넣어 깨운다.

고루틴의 초기 스택 크기는 **2KB**에 불과하며 스케줄링과 대기 전환이 커널이 아닌 유저스페이스에서 일어난다. 덕분에 개발자는 읽기 쉬운 동기식 코드 스타일을 유지하면서도 내부적으로는 순수 논블로킹 `epoll` 이벤트 루프의 확장성을 그대로 얻는다.

## 4. 프록시 성능의 핵심, Zero-Copy와 splice

수만 개 연결을 감시하는 문제를 `epoll`과 `netpoller`로 해결했다면, 프록시나 게이트웨이에서 두 번째로 큰 병목은 **데이터 복사 비용**이다. 클라이언트 소켓 `A`에서 받은 바이트를 목적지 소켓 `B`로 그대로 넘기는 TCP 프록시를 생각해 보자.

![일반 read와 write의 2회 CPU 복사와 Zero-Copy splice의 커널 내부 페이지 참조 전달 비교](/assets/images/network/epoll-netpoller-zerocopy/read-write-vs-zerocopy.png)

### 일반 read와 write 경로

전형적인 유저스페이스 복사 루프에서는 패킷 한 덩어리를 중계할 때마다 두 번의 CPU 메모리 복사와 네 번의 유저-커널 문맥 전환이 발생한다.

1. `read()` 호출로 유저스페이스에서 커널로 전환된 뒤 커널 수신 버퍼의 데이터를 유저스페이스 애플리케이션 버퍼로 복사한다.
2. 복사가 끝나면 커널에서 유저스페이스로 돌아온다.
3. `write()` 호출로 다시 커널로 전환된 뒤 유저스페이스 버퍼의 데이터를 반대편 소켓의 커널 송신 버퍼로 복사한다.
4. 복사가 끝나면 다시 유저스페이스로 돌아온다.

트래픽이 초당 수 기가비트에 이르면 데이터를 한 바이트도 수정하지 않고 그대로 넘기는데도 CPU와 메모리 대역폭이 복사에 전부 소진된다.

### Zero-Copy: sendfile과 splice

**Zero-Copy**는 데이터를 유저스페이스 메모리로 끌어올리지 않고 커널 공간 안에서 곧바로 목적지 FD로 넘기는 기법이다.

- **`sendfile(2)`**: 디스크 파일 FD에서 네트워크 소켓으로 정적 파일을 전송할 때 커널 페이지 캐시에서 소켓 송신 버퍼로 직접 전달한다.
- **`splice(2)`**: 입력과 출력 중 하나 이상이 파이프일 때 커널 내부 파이프 버퍼의 페이지 참조만 옮겨 두 FD 사이에 데이터를 전달한다. 소켓 `A`에서 커널 파이프로, 커널 파이프에서 소켓 `B`로 두 번 `splice`를 연결하면 TCP 프록시가 유저스페이스 복사 없이 소켓 간 데이터를 중계할 수 있다.

리눅스 환경에서 Go의 `io.Copy(dst, src)`를 두 `*net.TCPConn` 사이에 호출하면 표준 라이브러리의 `TCPConn.ReadFrom`이 내부적으로 `splice(2)` 경로를 자동으로 시도한다.

다만 Zero-Copy가 만능은 아니다. 프록시가 중간에서 TLS 복호화나 L7 HTTP 헤더 파싱, DLP 본문 검사를 수행해야 한다면 어차피 유저스페이스에서 바이트를 직접 읽고 가공해야 한다. 이처럼 Zero-Copy를 쓸 수 없는 구간에서는 `io.CopyBuffer`와 `sync.Pool`로 32KB 단위의 유저스페이스 버퍼를 재사용해 힙 할당과 가비지 컬렉션 부담을 최소화하는 것이 실무 최적화의 핵심이다.

## 5. 리눅스 확인 명령어

실행 중인 프록시나 Go 서버가 실제로 `epoll`과 `splice`를 타고 있는지, 프로세스의 FD 한계가 충분한지는 아래 명령어로 확인할 수 있다.

```bash
# 실행 중인 프로세스의 epoll과 splice 시스템 콜 호출 실시간 추적
sudo strace -f -e trace=epoll_ctl,epoll_wait,epoll_pwait,splice -p <PID>

# 현재 프로세스가 열고 있는 파일 디스크립터(소켓 포함) 개수 확인
ls /proc/<PID>/fd | wc -l

# 프로세스에 적용된 최대 오픈 파일(FD) 한계 확인
cat /proc/<PID>/limits | grep "Max open files"
```

고부하 테스트 중 `too many open files` 오류가 뜨면 코드 문제 이전에 프로세스의 `LimitNOFILE` 설정과 커널의 `fs.file-max` 값을 먼저 점검해야 한다.

## 참고 자료

- [Linux man-pages - epoll(7)](https://man7.org/linux/man-pages/man7/epoll.7.html)
- [Linux man-pages - splice(2)](https://man7.org/linux/man-pages/man2/splice.2.html)
- [Linux man-pages - sendfile(2)](https://man7.org/linux/man-pages/man2/sendfile.2.html)
- [Go Standard Library - net Package](https://pkg.go.dev/net)

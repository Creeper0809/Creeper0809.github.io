---
title: "NAT와 리눅스 방화벽이 동작하는 원리"
date: 2026-12-08 04:00:00 +0900
permalink: /network/nat-and-linux-firewall/
excerpt: "사설 IP와 공인 IP를 잇는 NAT와 NAPT 포트 변환, SNAT과 DNAT 및 MASQUERADE의 차이, 리눅스 커널 Netfilter 5개 훅과 라우팅 순서, conntrack 기반 Stateful 방화벽, iptables와 nftables 비교를 정리한다."
categories: ["네트워크"]
tags: ["NAT", "SNAT", "DNAT", "Netfilter", "iptables", "nftables", "conntrack", "리눅스", "네트워크"]
toc: true
---

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

이 글은 사설 IP 대역, 라우팅 테이블, TCP와 UDP 포트 개념을 바탕으로 주소 변환과 커널 패킷 필터링을 설명한다. 아래 두 글을 먼저 보면 `PREROUTING`과 `POSTROUTING`이 왜 라우팅 앞뒤로 나뉘는지 바로 연결된다.

- [IP 주소와 서브넷, CIDR, 라우팅 테이블이 동작하는 원리](/network/ip-subnet-cidr-routing/): 사설 IP 대역과 라우팅 테이블 경로 결정 원리
- [TCP와 UDP](/network/tcp-and-udp/): 포트 번호와 4-Tuple 연결 식별 원리
</div>

가정용 공유기 하나로 노트북과 스마트폰 여러 대가 동시에 인터넷에 접속하고 도커 컨테이너나 VPN 클라이언트가 사설 IP를 쓰면서 외부 웹 서버와 통신할 수 있는 이유는 경계 장비가 패킷의 IP와 포트 주소를 실시간으로 바꿔 주기 때문이다. 리눅스 서버에서는 이 주소 변환과 방화벽 필터링을 커널의 **Netfilter** 프레임워크가 맡는다.

## 1. NAT와 NAPT가 동작하는 원리

**NAT(Network Address Translation)**는 패킷이 라우터나 게이트웨이를 지날 때 IP 헤더의 출발지 또는 목적지 주소를 다른 IP로 재작성하는 기술이다. 초기 형태인 Basic NAT은 사설 IP 하나를 공인 IP 하나에 1:1로 대응시켰지만 오늘날 공유기와 클라우드 NAT 게이트웨이에서 쓰는 방식은 공인 IP 하나로 수많은 내부 장비를 처리하는 **NAPT(Network Address Port Translation)**다.

![내부 호스트 두 대가 같은 출발지 포트를 쓸 때 NAPT와 conntrack 테이블이 포트를 변환해 구분하는 구조](/assets/images/network/nat-and-linux-firewall/napt-snat-dnat.png)

위 그림처럼 내부 사설망의 `Host A`와 `Host B`가 공교롭게도 똑같은 임시 출발지 포트 `51000`을 열어 외부 웹 서버 `198.51.100.20:443`에 동시 접속했다고 가정하자.

1. `Host A`의 패킷이 게이트웨이에 도착하면 게이트웨이는 출발지 IP를 자신의 공인 IP `203.0.113.10`으로 바꾸고 출발지 포트도 비어 있는 `40001`로 바꾼 뒤 `192.168.0.10:51000 = 203.0.113.10:40001` 매핑을 커널 **conntrack** 테이블에 기록한다.
2. 이어서 `Host B`의 패킷이 도착하면 포트 `40001`이 이미 사용 중이므로 `40002`를 배정해 `192.168.0.20:51000 = 203.0.113.10:40002`를 기록한다. IP와 포트 값이 바뀌었으므로 IP 헤더와 TCP 헤더의 체크섬도 다시 계산한다.
3. 웹 서버가 응답을 `203.0.113.10:40001`로 돌려보내면 게이트웨이는 conntrack 테이블을 조회해 목적지를 원래 주소인 `192.168.0.10:51000`으로 되돌려 `Host A`에 전달한다.

외부 웹 서버 입장에서는 두 요청 모두 `203.0.113.10`에서 온 서로 다른 포트 연결로 보인다.

### SNAT, MASQUERADE, DNAT

NAT은 패킷의 어느 필드를 어느 시점에 바꾸느냐에 따라 세 가지 형태로 구분한다.

| 구분 | 변환 대상 | 동작 시점 | 대표 활용 |
| --- | --- | --- | --- |
| `SNAT` | 출발지 IP와 포트 | 패킷이 외부로 나갈 때 | 고정 공인 IP를 가진 클라우드 NAT 게이트웨이, VPN 출구 |
| `MASQUERADE` | 출발지 IP와 포트 | 패킷이 외부로 나갈 때 | DHCP로 공인 IP가 수시로 바뀌는 공유기와 동적 인터페이스 |
| `DNAT` | 목적지 IP와 포트 | 패킷이 내부로 들어올 때 | 공유기 포트 포워딩, 도커 포트 매핑, 쿠버네티스 `ClusterIP` |

`MASQUERADE`는 `SNAT`의 동적 변형이다. 변환할 공인 IP를 규칙에 고정해 적는 대신 패킷이 나가는 인터페이스의 현재 IP를 매번 읽어 사용한다. 고정 IP 환경에서는 인터페이스 조회 비용이 없는 `SNAT`이 성능 면에서 유리하다.

## 2. 리눅스 커널 Netfilter와 5개 훅

실무에서 방화벽이나 NAT 규칙을 설정할 때 `iptables`나 `nftables` 명령어를 쓴다. 이 둘은 유저스페이스 설정 도구이며 실제 패킷을 가로채 검사하고 수정하는 커널 내부 엔진은 **Netfilter**다.

Netfilter는 리눅스 커널 네트워크 스택의 다섯 지점에 **훅**을 걸어 두고 패킷이 지나갈 때마다 등록된 규칙을 평가한다.

![리눅스 커널 Netfilter 5개 훅 PREROUTING, INPUT, FORWARD, OUTPUT, POSTROUTING과 라우팅 결정 흐름](/assets/images/network/nat-and-linux-firewall/netfilter-hooks-flow.png)

다섯 개 훅이 라우팅 테이블 앞뒤로 배치된 순서를 이해하면 대부분의 리눅스 네트워킹 규칙이 자연스럽게 읽힌다.

- **`PREROUTING`**: NIC로 패킷이 들어온 직후 **라우팅 테이블을 조회하기 전**에 실행된다. 목적지 IP를 바꾸는 **DNAT**은 바뀐 목적지 주소를 기준으로 라우팅 경로가 새로 잡혀야 하므로 반드시 `PREROUTING`에서 수행한다.
- **`INPUT`**: 라우팅 결정 결과 목적지 IP가 이 서버 자신일 때 통과한다. 로컬 프로세스로 들어오는 SSH `22`나 HTTPS `443` 트래픽을 제어하는 호스트 방화벽 규칙을 두는 자리다.
- **`FORWARD`**: 라우팅 결정 결과 목적지 IP가 다른 호스트일 때 통과한다. 리눅스 서버가 공유기, VPN 게이트웨이, 도커 호스트처럼 패킷을 중계하려면 커널 파라미터 `net.ipv4.ip_forward = 1`이 활성화되어 있어야 이 경로가 열린다.
- **`OUTPUT`**: 서버 안의 로컬 프로세스가 직접 만들어 밖으로 내보내는 패킷이 통과한다.
- **`POSTROUTING`**: 라우팅 결정이 끝나고 출구 NIC로 나가기 직전에 실행된다. 패킷이 어느 출구 인터페이스로 나가는지 확정된 뒤에야 그 인터페이스에 맞는 출발지 IP로 바꿀 수 있으므로 **SNAT**과 **MASQUERADE**는 반드시 `POSTROUTING`에서 수행한다.

## 3. conntrack과 Stateful 방화벽

방화벽은 연결의 맥락을 기억하느냐에 따라 Stateless와 Stateful로 나뉜다.

**Stateless 방화벽**은 패킷 하나하나의 출발지와 목적지 IP, 포트 번호만 독립적으로 검사한다. 내부 서버가 외부 API의 `443` 포트로 HTTPS 요청을 보내면 돌아오는 응답 패킷의 목적지 포트는 커널이 임의로 고른 임시 포트다. Stateless 방화벽에서는 이 응답을 받기 위해 인바운드 임시 포트 대역 전체를 열어 두어야 하는 보안 약점이 생긴다.

리눅스 Netfilter는 커널의 **conntrack** 모듈로 모든 TCP, UDP, ICMP 흐름을 추적하는 **Stateful 방화벽**을 제공한다. 아웃바운드로 나간 패킷이 연결 추적 테이블에 등록되면 돌아오는 응답 패킷을 커널이 자동으로 기존 연결의 짝으로 인식해 통과시킨다.

| conntrack 상태 | 의미 |
| --- | --- |
| `NEW` | 추적 테이블에 없던 새로운 연결의 첫 패킷 |
| `ESTABLISHED` | 양방향 패킷 교환이 확인된 기존 연결의 후속 패킷 |
| `RELATED` | ICMP 목적지 도달 불가 오류나 FTP 데이터 채널처럼 기존 연결과 연관되어 파생된 패킷 |
| `INVALID` | 기존 연결과 맞지 않거나 비정상 TCP 플래그 조합을 가진 패킷 |

대규모 NAT 게이트웨이나 고트래픽 프록시 서버에서는 `conntrack` 테이블 고갈이 대표적인 실무 장애 원인이다. 동시 연결 수가 커널 상한인 `net.netfilter.nf_conntrack_max`에 도달하면 `dmesg`에 `nf_conntrack: table full, dropping packet` 로그가 찍히며 신규 패킷이 전부 드롭된다. 이때는 `nf_conntrack_max`와 해시 테이블 버킷 수인 `nf_conntrack_buckets`를 함께 조정하거나, 상태 추적이 필요 없는 대용량 경로에서는 `raw` 테이블의 `notrack` 설정으로 추적을 생략한다.

## 4. iptables와 nftables

오랫동안 리눅스 방화벽의 표준 도구였던 `iptables`는 최신 우분투, 데비안, RHEL 계열 배포판에서 **nftables**로 대체되었다. 내부적으로 같은 Netfilter 훅과 `conntrack` 엔진을 쓰지만 규칙 저장 구조와 성능에서 큰 차이가 있다.

| 비교 항목 | `iptables` | `nftables` |
| --- | --- | --- |
| 명령어 통합 | `iptables`, `ip6tables`, `arptables`, `ebtables` 분리 | `nft` 단일 도구와 `inet` 패밀리로 IPv4, IPv6 통합 |
| 다수 IP 매칭 | 규칙을 위에서 아래로 선형 탐색 | Set과 Map 자료구조로 수만 개 IP와 CIDR을 해시 조회 |
| 규칙 갱신 | 전체 테이블을 읽어 덮어쓰는 구조 | 트랜잭션 단위의 원자적 규칙 교체 |
| 체인 구성 | 기본 체인이 미리 고정 생성됨 | 필요한 훅과 우선순위만 Base Chain으로 직접 선언 |

최신 리눅스 배포판에서 `iptables` 명령어를 실행해 보면 실제로는 `iptables-nft` 호환 계층을 통해 내부적으로 `nftables` 커널 API로 번역되어 동작하는 경우가 많다.

Stateful 호스트 방화벽과 VPN 출구 NAT을 함께 설정하는 기본 `nftables` 구성은 아래 형태다.

```text
table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;
        iif "lo" accept
        ct state established,related accept
        ct state invalid drop
        tcp dport { 22, 443 } accept
    }

    chain forward {
        type filter hook forward priority 0; policy drop;
        ct state established,related accept
        iifname "tun0" oifname "eth0" accept
    }
}

table ip nat {
    chain postrouting {
        type nat hook postrouting priority 100;
        oifname "eth0" masquerade
    }
}
```

`input` 체인 기본 정책을 `drop`으로 막아 둔 뒤 `ct state established,related accept` 한 줄로 아웃바운드 요청의 응답을 안전하게 허용하고 `nat` 테이블의 `postrouting` 훅에서 `eth0`으로 나가는 트래픽에 `masquerade`를 적용하는 전형적인 리눅스 게이트웨이 패턴이다.

## 5. 리눅스 확인 명령어

리눅스 서버에서 현재 적용된 방화벽 규칙, NAT 매핑, `conntrack` 사용량을 확인할 때는 아래 명령어를 사용한다.

```bash
# 현재 적용된 전체 nftables 규칙셋 확인
sudo nft list ruleset

# iptables 환경에서 NAT 테이블 규칙과 매칭 패킷 수 확인
sudo iptables -t nat -L -n -v

# 현재 커널이 추적 중인 실시간 conntrack NAT 매핑 조회
sudo conntrack -L

# IP 포워딩 상태와 conntrack 현재 엔트리 수 및 상한 확인
sysctl net.ipv4.ip_forward net.netfilter.nf_conntrack_count net.netfilter.nf_conntrack_max
```

패킷이 서버에 도착했는데도 외부로 포워딩되지 않을 때는 `net.ipv4.ip_forward`가 `1`인지, `FORWARD` 체인에서 드롭되고 있는지, `POSTROUTING`에 SNAT이나 MASQUERADE 규칙이 걸려 있는지 순서대로 확인하면 원인을 빠르게 좁힐 수 있다.

## 참고 자료

- [RFC 3022 - Traditional IP Network Address Translator (Traditional NAT)](https://datatracker.ietf.org/doc/html/rfc3022)
- [RFC 4787 - Network Address Translation (NAT) Behavioral Requirements for Unicast UDP](https://datatracker.ietf.org/doc/html/rfc4787)
- [nftables Wiki - Netfilter hooks](https://wiki.nftables.org/wiki-nftables/index.php/Netfilter_hooks)
- [The Linux Kernel Documentation - Netfilter Conntrack Sysfs Variables](https://www.kernel.org/doc/html/latest/networking/nf_conntrack-sysctl.html)

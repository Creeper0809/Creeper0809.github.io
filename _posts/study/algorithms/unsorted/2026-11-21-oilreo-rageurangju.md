---
title: "오일러 - 라그랑주"
permalink: /study/algorithms/unsorted/oilreo-rageurangju/
categories: ["알고리즘"]
tags: ["미적분학", "오일러 - 라그랑주"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "함수 자체를 바꾸는 최적화에서 변분을 계산하고, 오일러–라그랑주 방정식으로 직선 경로와 운동 방정식을 유도한다."
---

두 점을 잇는 경로 중 가장 짧은 경로를 찾는다고 하자. 선택할 대상은 숫자 하나가 아니라 경로 전체 $$y(x)$$다. 경로를 입력받아 길이라는 숫자를 내놓는 식을 **범함수(functional)**라고 한다.

## 함수에 값을 매기는 적분

범함수를 다음 형태로 두자.

$$
J[y]=\int_a^b L(x,y(x),y'(x))\,dx
$$

예를 들어 평면에서 그래프의 길이를 구할 때는 $$L=\sqrt{1+(y')^2}$$다. 양 끝점 y(a), y(b)를 고정하고 그 사이의 함수 모양을 바꾸어 J가 최소가 되는 경로를 찾는다.

일반 함수 f의 내부 극값에서 도함수가 0인 것처럼, 여기서는 경로를 조금 바꾸었을 때 J의 일차 변화가 0이어야 한다. 이를 정류 조건이라고 한다. 정류점에는 최솟값뿐 아니라 최댓값이나 안장점도 포함될 수 있다.

## 경로를 조금 흔들기

시험 함수 η를 이용해 $$y_\varepsilon(x)=y(x)+\varepsilon\eta(x)$$로 바꾼다. 양 끝점을 고정했으므로 $$\eta(a)=\eta(b)=0$$이다. L과 y가 필요한 만큼 매끄럽다고 가정하고 ε로 미분한다.

$$
\left.\frac d{d\varepsilon}J[y_\varepsilon]\right|_{\varepsilon=0}
=\int_a^b\left(L_y\eta+L_{y'}\eta'\right)dx
$$

두 번째 항을 부분적분하면 η의 미분을 제거할 수 있다.

$$
\int_a^b L_{y'}\eta'\,dx
=[L_{y'}\eta]_a^b-\int_a^b\frac d{dx}L_{y'}\eta\,dx
$$

끝점에서 η가 0이므로 경계항은 사라진다. 따라서 모든 허용되는 η에 대해 다음 적분이 0이어야 한다.

$$
\int_a^b\left(L_y-\frac d{dx}L_{y'}\right)\eta\,dx=0
$$

변분법의 기본 보조정리를 적용하면 괄호 안이 0이어야 한다. 이것이 오일러–라그랑주 방정식이다.

$$
\boxed{\frac{\partial L}{\partial y}-\frac d{dx}\frac{\partial L}{\partial y'}=0}
$$

고정된 끝점에서의 정류 조건과 유도는 [Figueroa-O’Farrill의 변분법 강의 노트](https://webhomes.maths.ed.ac.uk/~jmf/Teaching/Lectures/CoV.pdf) 5절에서도 확인할 수 있다.

## 두 점 사이에서 직선이 나오는 과정

$$L=\sqrt{1+(y')^2}$$에는 y 자체가 없으므로 $$L_y=0$$이다. 따라서 다음 값이 상수여야 한다.

$$
\frac{y'}{\sqrt{1+(y')^2}}=C
$$

함수 $$u/\sqrt{1+u^2}$$가 증가하므로 y'도 상수다. 즉 $$y=mx+c$$이고, 양 끝점으로 m과 c가 결정된다.

정류 조건만으로 최소성을 확정하는 과정은 별도로 필요하다. 이 예에서는 적분 삼각부등식으로 경로 길이가 두 끝점 사이의 직선 거리 이상임을 보일 수 있고, 직선이 그 하한을 달성한다.

## 운동 방정식으로 읽기

위치를 q(t), 질량을 m, 퍼텐셜을 V(q)라 두고 $$L=\tfrac12m\dot q^2-V(q)$$를 사용하자. 시간 t에 대한 오일러–라그랑주 식을 계산하면 다음과 같다.

$$
-V'(q)-\frac d{dt}(m\dot q)=0
\quad\Longrightarrow\quad
m\ddot q=-V'(q)
$$

힘이 퍼텐셜의 음의 기울기로 주어지는 운동 방정식이다. 여러 좌표가 있으면 각 좌표에 대해 같은 형태의 방정식을 세운다.

## 경계 조건과 제약

앞의 유도에서는 끝점을 고정했다. 끝점이 자유로우면 부분적분의 경계항을 그대로 고려해야 하며 자연 경계 조건이 추가될 수 있다. 적분값을 고정하는 등의 제약이 있으면 라그랑주 승수로 제약을 반영한 뒤 변분을 계산한다.

이 글의 오일러–라그랑주 방정식은 연속적인 함수 최적화의 식이다. 최소 비용을 구한다는 공통점은 있지만, 이산 DP에서 라그랑주 벌점을 주는 [Aliens Trick](/study/algorithms/unsorted/aliens-trick/)과는 계산 대상과 적용 조건이 다르다.

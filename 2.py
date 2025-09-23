def solve():
    n = int(input())
    l = [0] * n
    r = [0] * n

    for i in range(n):
        l[i], r[i] = map(int, input().split())
    ans = 0
    ans = 2 * n

    for i in range(1, n):
        if l[i] >= r[i - 1] or r[i] <= l[i - 1]:
            ans += (r[i] - l[i]) + (r[i - 1] - l[i - 1])
        else:
            ans += abs(l[i] - l[i - 1]) + abs(r[i] - r[i - 1])
    ans += (r[0] - l[0]) + (r[n - 1] - l[n - 1])
    print(ans)


solve()

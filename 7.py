a = list()
for i in range(3):
    a.append(list(map(int, input().split())))

for _ in range(10):
    for i in range(3):
        a[i][i] = 0

    for i in range(3):
        for j in range(i):
            if a[i][j] > 0:
                a[j][i] -= a[i][j]
                a[i][j] = 0

    for i in range(3):
        for j in range(3):
            if a[i][j] < 0:
                a[j][i] = -a[i][j]
                a[i][j] = 0

    for i in range(3):
        for j in range(3):
            for k in range(3):
                if a[i][j] > 0 and a[j][k] > 0:
                    minn = min(a[i][j], a[j][k])
                    a[i][j] -= minn
                    a[j][k] -= minn
                    a[i][k] += minn

print(*a[0])
print(*a[1])
print(*a[2])

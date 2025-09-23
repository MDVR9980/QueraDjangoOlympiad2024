key = input()
q = int(input())
guess = [input() for _ in range(q)]
flag = False
for s in guess:
    if flag:
        print("Game Over")
        continue

    if len(s) != len(key):
        print("Invalid Length")
        continue

    r = ["R"] * len(s)
    c = {}
    for ch in key:
        c[ch] = c.get(ch, 0) + 1

    for i in range(len(s)):
        if s[i] == key[i]:
            r[i] = "G"
            c[s[i]] -= 1

    for i in range(len(s)):
        if r[i] == "R" and s[i] in c and c[s[i]] > 0:
            r[i] = "Y"
            c[s[i]] -= 1

    res = "".join(r)
    print(res)
    if s == key:
        flag = True

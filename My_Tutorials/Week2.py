import numpy as np

x = np.ones((2,5))
print(x)


x = np.linspace(0, 2 * np.pi, 100)
y = np.sin(x)
print(x,"x")
print(y,"y")
print(np.sin(x))


a = np.array([20, 30, 40, 50])
b = np.arange(4)
print(a*b)
print(a+b)
print(a+b)
print(10 * np.sin(a))
print(b**2)

scores = np.array([
[55, 62, 71, 68],
[78, 85, 88, 90],
[45, 50, 48, 52],
[90, 92, 94, 96],
[60, 65, 70, 75]
])

print(scores)



scores.shape



average_score = scores.mean()
print(average_score)


Average_score_per_student = np.mean(scores, axis=1)
print(Average_score_per_student)


Average_score_per_assesment = np.mean(scores, axis=0)
print(Average_score_per_assesment)


if (Average_score_per_student  <=40).all():
    print("fail")
else:
    print("pass")



df = scores


df


for i, avg in enumerate(Average_score_per_student):
    if avg >= 70:
        print(f"student {i} = distinction (average: {avg})")
    elif avg >= 40:
        print(f"student {i} = pass")
    else:
        print(f"student {i} = fail")
        print.values(avg)
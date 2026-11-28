import matplotlib.pyplot as plt
import numpy as np
from sklearn import svm
X = np.array([0.8, 1.2, 2.1, 2.9, 4.3, 5.8, 7.1, 3.6, 4.9, 6.2, 7.3, 8.1, 9.0, 8.8])
y = np.array([2.4, 0.9, 3.4, 1.7, 4.1, 2.6, 3.2, 6.9, 7.6, 6.1, 8.3, 7.0, 9.1, 5.4])

plt.figure(figsize=(6, 4.5))
plt.scatter(X, y)
plt.xlabel('X')
plt.ylabel('y')
plt.savefig('figs/linear_data.png', dpi=150)
plt.show()

training_X = np.vstack((X, y)).T
training_y = [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1]
clf = svm.SVC(kernel='linear', C=1.0)
clf.fit(training_X, training_y)
w = clf.coef_[0]
a = -w[0] / w[1]
b = -clf.intercept_[0] / w[1]
print('w =', w)
print('уравнение границы: y = %.3f * x + %.3f' % (a, b))
print('ширина зазора между классами: %.3f' % (2 / np.linalg.norm(w)))
XX = np.linspace(0, 10)
yy = a * XX + b
plt.figure(figsize=(6, 4.5))
plt.plot(XX, yy, 'k-', label='граница решения')
plt.scatter(training_X[:, 0], training_X[:, 1], c=training_y)
plt.scatter(clf.support_vectors_[:, 0], clf.support_vectors_[:, 1],
            s=140, facecolors='none', edgecolors='k', label='опорные векторы')
plt.xlabel('X')
plt.ylabel('y')
plt.legend()
plt.savefig('figs/linear_boundary.png', dpi=150)
plt.show()
pred = clf.predict(training_X)
print('предсказания:', pred)
print('истинные метки:', training_y)
print('правильно: %d из %d' % ((pred == training_y).sum(), len(training_y)))
print('опорных векторов: %d' % len(clf.support_vectors_))
for point in [(6.5, 6.8), (3.0, 2.0)]:
    res = clf.predict(np.array([point]))[0]
    print('точка %s -> класс %d' % (str(point), res))

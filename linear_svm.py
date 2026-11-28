# Линейный SVM на своих фиктивных данных
import matplotlib.pyplot as plt
import numpy as np
from sklearn import svm

# фиктивные данные (14 точек): X - по горизонтали, y - по вертикали
X = np.array([0.8, 1.2, 2.1, 2.9, 4.3, 5.8, 7.1, 3.6, 4.9, 6.2, 7.3, 8.1, 9.0, 8.8])
y = np.array([2.4, 0.9, 3.4, 1.7, 4.1, 2.6, 3.2, 6.9, 7.6, 6.1, 8.3, 7.0, 9.1, 5.4])

# график неклассифицированных данных
plt.figure(figsize=(6, 4.5))
plt.scatter(X, y)
plt.xlabel('X')
plt.ylabel('y')
plt.savefig('figs/linear_data.png', dpi=150)
plt.show()

# формирование данных для обучения модели
training_X = np.vstack((X, y)).T
# метки классов: 0 - нижний левый кластер, 1 - верхний правый
training_y = [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1]

# определение модели (линейная)
clf = svm.SVC(kernel='linear', C=1.0)

# обучение модели
clf.fit(training_X, training_y)

# получаем значение веса для линейного уравнения из обученной модели SVM
w = clf.coef_[0]

# получаем смещение по оси y для линейного уравнения
a = -w[0] / w[1]
b = -clf.intercept_[0] / w[1]

print('w =', w)
print('уравнение границы: y = %.3f * x + %.3f' % (a, b))
print('ширина зазора между классами: %.3f' % (2 / np.linalg.norm(w)))

# создаём пространство по оси x для точек данных
XX = np.linspace(0, 10)

# получаем значения y для построения границы принятия решений
yy = a * XX + b

# строим границу принятия решений
plt.figure(figsize=(6, 4.5))
plt.plot(XX, yy, 'k-', label='граница решения')
# визуализируем
plt.scatter(training_X[:, 0], training_X[:, 1], c=training_y)
# обводим опорные векторы, чтобы было видно, по каким точкам строилась линия
plt.scatter(clf.support_vectors_[:, 0], clf.support_vectors_[:, 1],
            s=140, facecolors='none', edgecolors='k', label='опорные векторы')
plt.xlabel('X')
plt.ylabel('y')
plt.legend()
plt.savefig('figs/linear_boundary.png', dpi=150)
plt.show()

# проверка: как модель разложила обучающие точки
pred = clf.predict(training_X)
print('предсказания:', pred)
print('истинные метки:', training_y)
print('правильно: %d из %d' % ((pred == training_y).sum(), len(training_y)))
print('опорных векторов: %d' % len(clf.support_vectors_))

# новые точки - проверим, куда их отнесёт модель
for point in [(6.5, 6.8), (3.0, 2.0)]:
    res = clf.predict(np.array([point]))[0]
    print('точка %s -> класс %d' % (str(point), res))

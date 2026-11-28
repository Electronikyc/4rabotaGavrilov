import matplotlib.pyplot as plt
import numpy as np
from sklearn import datasets
from sklearn import svm

circle_X, circle_y = datasets.make_circles(n_samples=280, factor=0.45,
                                           noise=0.07, random_state=21)

plt.figure(figsize=(6, 4.5))
plt.scatter(circle_X[:, 0], circle_X[:, 1], c=circle_y, marker='.')
plt.xlabel('x1')
plt.ylabel('x2')
plt.savefig('figs/nonlinear_data.png', dpi=150)
plt.show()

nonlinear_clf = svm.SVC(kernel='rbf', C=1.0)

nonlinear_clf.fit(circle_X, circle_y)

def plot_decision_boundary(model, ax=None):
    if ax is None:
        ax = plt.gca()

    xlim = ax.get_xlim()
    ylim = ax.get_ylim()

    x = np.linspace(xlim[0], xlim[1], 30)
    y = np.linspace(ylim[0], ylim[1], 30)
    Y, X = np.meshgrid(y, x)

    xy = np.vstack([X.ravel(), Y.ravel()]).T

    P = model.decision_function(xy).reshape(X.shape)

    ax.contour(X, Y, P,
               levels=[0], alpha=0.5,
               linestyles=['-'])

plt.figure(figsize=(6, 4.5))
plt.scatter(circle_X[:, 0], circle_X[:, 1], c=circle_y, s=50)
plot_decision_boundary(nonlinear_clf)
plt.scatter(nonlinear_clf.support_vectors_[:, 0],
            nonlinear_clf.support_vectors_[:, 1], s=50, lw=1, facecolors='none',
            edgecolors='k')
plt.xlabel('x1')
plt.ylabel('x2')
plt.savefig('figs/nonlinear_boundary.png', dpi=150)
plt.show()

print('rbf, C=1.0 -> точность %.4f' % nonlinear_clf.score(circle_X, circle_y))
print('опорных векторов: %d из %d' % (len(nonlinear_clf.support_vectors_), len(circle_X)))

for kernel in ['linear', 'poly', 'sigmoid']:
    m = svm.SVC(kernel=kernel, C=1.0, degree=3)
    m.fit(circle_X, circle_y)
    print('%-8s -> точность %.4f, опорных векторов %d'
          % (kernel, m.score(circle_X, circle_y), len(m.support_vectors_)))

poly_clf = svm.SVC(kernel='poly', C=1.0, degree=3)
poly_clf.fit(circle_X, circle_y)

plt.figure(figsize=(6, 4.5))
plt.scatter(circle_X[:, 0], circle_X[:, 1], c=circle_y, s=50)
plot_decision_boundary(poly_clf)
plt.xlabel('x1')
plt.ylabel('x2')
plt.title('полиномиальное ядро, degree=3')
plt.savefig('figs/nonlinear_poly.png', dpi=150)
plt.show()

# -*- coding: utf-8 -*-
# Сборка отчёта по практической работе (SVM)
import json
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
FIGS = os.path.join(BASE, 'figs')
OUT = os.path.join(os.path.dirname(BASE), 'Практическая работа SVM.docx')

# номера страниц для содержания (заполняются отдельным проходом)
TOC_FILE = os.path.join(BASE, 'toc_pages.json')
TOC_PAGE_LIST = [0] * 16
if os.path.exists(TOC_FILE):
    with open(TOC_FILE, encoding='utf-8') as f:
        TOC_PAGE_LIST = json.load(f)

doc = Document()

# ---------- страница и базовый стиль ----------
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(3)
sec.right_margin = Cm(1.5)
sec.top_margin = Cm(2)
sec.bottom_margin = Cm(2)

normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(14)
normal.font.color.rgb = RGBColor(0, 0, 0)
pf = normal.paragraph_format
pf.line_spacing = 1.5
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.first_line_indent = Cm(1.25)
normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')


def set_heading_style(name, size, before, after):
    st = doc.styles[name]
    st.font.name = 'Times New Roman'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    p = st.paragraph_format
    p.first_line_indent = Cm(0)
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    p.line_spacing = 1.5
    p.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT


set_heading_style('Heading 1', 16, 18, 10)
set_heading_style('Heading 2', 14, 12, 8)


def shade(paragraph, fill='F2F2F2'):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    paragraph._p.get_or_add_pPr().append(shd)


def border(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    for side in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement('w:' + side)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '4')
        el.set(qn('w:space'), '4')
        el.set(qn('w:color'), 'CCCCCC')
        pBdr.append(el)
    pPr.append(pBdr)


def P(text='', align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25, bold=False,
      size=None, italic=False, space_after=0, keep=False, style=None):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(indent)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = keep
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    return p


def bullet(text, indent=1.25):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(indent)
    p.paragraph_format.left_indent = Cm(indent + 0.6)
    p.add_run('– ' + text)
    return p


def caption(text, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(12)
    return p


def figure(path, caps, width=13.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.add_run().add_picture(path, width=Cm(width))
    caption(caps)


def listing(path, caps, size=9):
    caption(caps, align=WD_ALIGN_PARAGRAPH.LEFT)
    with open(path, encoding='utf-8') as f:
        lines = f.read().replace('\t', '    ').rstrip('\n').split('\n')
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    shade(p)
    border(p)
    for i, line in enumerate(lines):
        r = p.add_run(line if line else ' ')
        r.font.name = 'Consolas'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
        r.font.size = Pt(size)
        if i < len(lines) - 1:
            r.add_break()
    return p


def formula(text, size=13):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.name = 'Cambria Math'
    r.font.size = Pt(size)
    return p


def toc_line(text, page):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.tab_stops.add_tab_stop(
        Cm(16.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    p.add_run(text + '\t' + str(page))
    return p


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'PAGE'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.size = Pt(12)


footer_p = sec.footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer_p.paragraph_format.first_line_indent = Cm(0)
add_page_number(footer_p)
sec.different_first_page_header_footer = True

# ---------- титульный лист ----------
for text in ['МИНИСТЕРСТВО ОБРАЗОВАНИЯ НОВОСИБИРСКОЙ ОБЛАСТИ',
             'ГБПОУ НСО «Новосибирский авиационный технический колледж',
             'им. Б.С. Галущака»']:
    P(text, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, bold=True, size=12)
for _ in range(6):
    P('', indent=0)
P('ПРАКТИЧЕСКАЯ РАБОТА', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
  bold=True, size=18)
P('по дисциплине «Основы машинного обучения»',
  align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
P('', indent=0)
P('Метод опорных векторов: линейный', align=WD_ALIGN_PARAGRAPH.CENTER,
  indent=0, bold=True, size=15)
P('и нелинейный SVM', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0,
  bold=True, size=15)
for _ in range(5):
    P('', indent=0)
P('Выполнил: студент группы ______', align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
  size=13)
P('_____________________________', align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
  size=13)
P('Проверил: Нищерикова Л.А.', align=WD_ALIGN_PARAGRAPH.LEFT, indent=0,
  size=13)
for _ in range(6):
    P('', indent=0)
P('Новосибирск', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
P('2026', align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)

# ---------- содержание ----------
toc_head = doc.add_paragraph('Содержание', style='Heading 1')
toc_head.paragraph_format.page_break_before = True
for text, page in [
    ('1. Задание', TOC_PAGE_LIST[0]),
    ('2. Краткие теоретические сведения', TOC_PAGE_LIST[1]),
    ('2.1. Гиперплоскость и зазор', TOC_PAGE_LIST[2]),
    ('2.2. Функции ядра', TOC_PAGE_LIST[3]),
    ('2.3. Параметры C и gamma', TOC_PAGE_LIST[4]),
    ('3. Линейный SVM', TOC_PAGE_LIST[5]),
    ('3.1. Данные', TOC_PAGE_LIST[6]),
    ('3.2. Код программы', TOC_PAGE_LIST[7]),
    ('3.3. Результат работы', TOC_PAGE_LIST[8]),
    ('4. Нелинейный SVM', TOC_PAGE_LIST[9]),
    ('4.1. Данные', TOC_PAGE_LIST[10]),
    ('4.2. Код программы', TOC_PAGE_LIST[11]),
    ('4.3. Результат работы', TOC_PAGE_LIST[12]),
    ('4.4. Сравнение ядер', TOC_PAGE_LIST[13]),
    ('5. Заключение', TOC_PAGE_LIST[14]),
    ('Список использованных источников', TOC_PAGE_LIST[15]),
]:
    toc_line(text, page)

doc.add_page_break()

# ---------- 1. задание ----------
h_task = doc.add_paragraph('1. Задание', style='Heading 1')
h_task.paragraph_format.page_break_before = True
P('В файле с методическим материалом «SVM метод опорных векторов» разобраны два '
  'примера: линейный метод опорных векторов на небольших фиктивных данных и '
  'нелинейный SVM с ядром RBF на данных, которые генерирует функция '
  'make_circles. Нужно повторить оба примера отдельно друг от друга, то есть '
  'двумя самостоятельными программами.')
P('Отдельное требование в методичке выделено капсом: использовать свои фиктивные '
  'данные, потому что с данными из статьи график получится другим. Поэтому набор '
  'точек для линейного SVM я придумал сам, а в нелинейном примере поменял '
  'параметры генератора – количество точек, шум и радиус внутреннего кольца.')
P('Что требуется получить в итоге:')
bullet('для линейного SVM – график исходных точек, обученную модель с линейным '
       'ядром, уравнение границы решения и график с проведённой линией;')
bullet('для нелинейного SVM – график исходных данных, модель с ядром RBF, '
       'границу решения и отметку опорных векторов.')
P('Дополнительно я вывел в консоль числовые результаты: вектор весов, ширину '
  'зазора между классами, количество опорных векторов и точность на обучающей '
  'выборке. Так проще проверять, что модель не просто нарисовала картинку, а '
  'действительно что-то обучила.')

# ---------- 2. теория ----------
doc.add_paragraph('2. Краткие теоретические сведения', style='Heading 1')
P('Метод опорных векторов (support vector machine, SVM) – это алгоритм обучения '
  'с учителем, который решает задачи классификации, регрессии и поиска выбросов. '
  'В работе рассматривается только классификация.')

doc.add_paragraph('2.1. Гиперплоскость и зазор', style='Heading 2')
P('Задача ставится так: есть объекты с двумя признаками и метки классов, нужно '
  'провести между классами прямую. Через признаки она записывается уравнением')
formula('w · x + b = 0')
P('где w – вектор весов (нормаль к прямой), b – смещение. Класс точки '
  'определяется по знаку выражения w · x + b: плюс – один класс, минус – другой. '
  'В двумерном случае это прямая, в общем случае – гиперплоскость, поэтому в '
  'литературе говорят именно о гиперплоскости.')
P('Таких прямых, если классы разделимы, можно провести бесконечно много. SVM '
  'выбирает из них ту, у которой расстояние до ближайших точек каждого класса '
  'максимально. Это расстояние называется зазором (margin), а сами ближайшие '
  'точки – опорными векторами. Если убрать все остальные точки и оставить только '
  'опорные, граница не изменится. Именно поэтому метод называется методом '
  'опорных векторов: в решении участвует небольшая часть выборки.')
P('Формально задача в «мягком» варианте (soft margin), который и реализован в '
  'библиотеке scikit-learn, выглядит так:')
formula('min  ½‖w‖² + C·Σξᵢ   при   yᵢ(w·xᵢ + b) ≥ 1 − ξᵢ,   ξᵢ ≥ 0')
P('Слагаемое ½‖w‖² отвечает за ширину зазора, а сумма ξᵢ – за ошибки: ξᵢ = 0, '
  'если точка лежит по свою сторону зазора, и ξᵢ > 0, если точка попала внутрь '
  'зазора или на чужую сторону. Параметр C регулирует, что для нас важнее – '
  'широкий зазор или отсутствие ошибок.')
P('Переход от геометрии к вычислениям в scikit-learn не виден: модель обучается '
  'на матрице признаков X и векторе меток y, после чего прямая восстанавливается '
  'из атрибутов coef_ и intercept_.')

doc.add_paragraph('2.2. Функции ядра', style='Heading 2')
P('Если классы нельзя разделить прямой, их можно перевести в пространство '
  'большей размерности, где разделяющая плоскость уже существует. Ядро позволяет '
  'делать это без явного пересчёта координат, только через скалярные '
  'произведения. В scikit-learn ядро задаётся параметром kernel.')
P('Линейное ядро (linear) – это обычное скалярное произведение:')
formula('K(x₁, x₂) = x₁ · x₂')
P('Полиномиальное ядро (poly) – степень d и свободный член a:')
formula('K(x₁, x₂) = (a + x₁ · x₂)^d')
P('Ядро радиально-базисной функции (rbf, гауссово):')
formula('K(x₁, x₂) = exp(−γ · ‖x₁ − x₂‖²)')
P('Сигмоидное ядро (sigmoid), по смыслу близкое к нейронной сети:')
formula('K(x₁, x₂) = tanh(α · x₁ · x₂ + C)')
P('В методичке про RBF написано, что ‖x₁ − x₂‖ – «это скалярное произведение '
  'ваших признаков». На самом деле это евклидово расстояние между точками, а '
  'скалярным произведением называется x₁ · x₂. Для формулы это существенно: '
  'именно расстояние возводится в квадрат и умножается на gamma.')

doc.add_paragraph('2.3. Параметры C и gamma', style='Heading 2')
P('В обоих примерах я оставил C = 1.0, как в методичке. Этот параметр задаёт '
  'цену ошибки: чем больше C, тем сильнее модель старается не ошибаться на '
  'обучающих точках и тем сильнее изгибается граница. Слишком большой C ведёт к '
  'переобучению, слишком маленький – к почти прямой границе, которая путает '
  'классы.')
P('Параметр gamma есть только у ядра RBF. Он показывает, насколько далеко '
  'действует влияние одной точки. При большом gamma каждая точка влияет только '
  'на своих соседей, и граница получается очень изрезанной; при маленьком – '
  'граница почти линейная. По умолчанию в scikit-learn стоит gamma = "scale", '
  'то есть значение подбирается автоматически по числу признаков и разбросу '
  'данных, и в коде его можно не указывать.')

# ---------- 3. линейный ----------
doc.add_paragraph('3. Линейный SVM', style='Heading 1')
P('Программа linear_svm.py повторяет первый пример из методички: небольшая '
  'таблица фиктивных точек, две метки класса, линейное ядро и график границы '
  'решения.')

doc.add_paragraph('3.1. Данные', style='Heading 2')
P('Я придумал 14 точек: семь относятся к нижнему классу (метка 0) и семь – к '
  'верхнему (метка 1). Точки подобраны так, чтобы классы разделялись прямой, но '
  'не лежали идеально ровными рядами: зазор между ними неровный, поэтому '
  'опорных векторов должно получиться больше двух.')
P('Сначала я расставил точки почти по диагонали и получил почти горизонтальную '
  'границу – на пример из методички это было не похоже. Пришлось переделать: '
  'сдвинуть пару точек вправо-вниз и влево-вверх, чтобы линия пошла под наклоном.')
P('Данные сведены в таблицу 1.')

caption('Таблица 1 – Фиктивные данные для линейного SVM')
t = doc.add_table(rows=15, cols=4)
t.style = 'Table Grid'
t.alignment = WD_TABLE_ALIGNMENT.CENTER
head = ['Номер точки', 'X (признак 1)', 'y (признак 2)', 'Класс']
rows = [
    (0.8, 2.4, 0), (1.2, 0.9, 0), (2.1, 3.4, 0), (2.9, 1.7, 0),
    (4.3, 4.1, 0), (5.8, 2.6, 0), (7.1, 3.2, 0),
    (3.6, 6.9, 1), (4.9, 7.6, 1), (6.2, 6.1, 1), (7.3, 8.3, 1),
    (8.1, 7.0, 1), (9.0, 9.1, 1), (8.8, 5.4, 1),
]
for j, text in enumerate(head):
    cell = t.rows[0].cells[j]
    cell.text = ''
    par = cell.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.0
    r = par.add_run(text)
    r.bold = True
    r.font.size = Pt(11)
for i, (x1, x2, cls) in enumerate(rows, start=1):
    vals = [str(i), ('%.1f' % x1).replace('.', ','),
            ('%.1f' % x2).replace('.', ','), str(cls)]
    for j, val in enumerate(vals):
        cell = t.rows[i].cells[j]
        cell.text = ''
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(val)
        r.font.size = Pt(11)
for row in t.rows:
    for cell in row.cells:
        cell.width = Cm(4)

sp = P('', indent=0)
sp.paragraph_format.space_after = Pt(6)

P('График необработанных данных строится одной строкой plt.scatter(X, y), '
  'поэтому на нём ещё не видно, где какой класс – точки просто нанесены на '
  'плоскость (рисунок 1).')
figure(os.path.join(FIGS, 'linear_data.png'),
       'Рисунок 1 – Исходные точки без разметки классов')

doc.add_paragraph('3.2. Код программы', style='Heading 2')
P('Полный текст программы приведён в листинге 1. Логика такая: массив X – это '
  'координата по горизонтали, массив y – по вертикали, из них собирается матрица '
  'признаков training_X размера 14×2, а метки классов задаются отдельным списком '
  'training_y.')
listing(os.path.join(BASE, 'linear_svm.py'),
        'Листинг 1 – Линейный SVM (файл linear_svm.py)')
P('Отдельно поясню два места, которые в методичке почти не разобраны.')
P('Первое – матрица признаков. Функция np.vstack((X, y)) составляет из двух '
  'одномерных массивов матрицу 2×14, а .T её транспонирует, то есть получается '
  '14 строк по два столбца: в каждой строке одна точка. Именно такой формат '
  'ожидает метод fit.')
P('Второе – восстановление уравнения прямой. Обученная модель хранит веса в '
  'clf.coef_ и смещение в clf.intercept_. Уравнение w₀·x + w₁·y + b = 0 нужно '
  'разрешить относительно y:')
formula('y = −(w₀ / w₁)·x − b / w₁')
P('В коде это переменные a и b, после чего y считается по сетке XX. Без этих '
  'преобразований модель рисует только области классов, а саму линию приходится '
  'доставать вручную.')

doc.add_paragraph('3.3. Результат работы', style='Heading 2')
P('Программа обучилась без ошибок и разложила все 14 точек правильно. Значения, '
  'которые она вывела в консоль:')
bullet('вектор весов w = [0,238 0,774];')
bullet('уравнение границы y = −0,308·x + 6,717;')
bullet('ширина зазора между классами 2,47;')
bullet('опорных векторов 3 – две точки верхнего класса и одна нижняя;')
bullet('правильно классифицировано 14 из 14 точек.')
P('На рисунке 2 видно, что линия проходит между кластерами, а точки, обведённые '
  'кружком, – это и есть опорные векторы. Остальные точки на положение линии не '
  'влияют: если их сдвинуть, граница останется примерно там же.')
figure(os.path.join(FIGS, 'linear_boundary.png'),
       'Рисунок 2 – Граница решения линейного SVM и опорные векторы')
P('Проверил модель и на новых точках, которых в обучении не было: точка (6,5; '
  '6,8) отнесена к классу 1, точка (3,0; 2,0) – к классу 0. Это ожидаемо: первая '
  'лежит выше линии, вторая ниже.')
P('Вывод по линейному примеру: модель работает, но только потому, что я сам '
  'подобрал данные, которые разделяются прямой. Если классы расположены '
  'вложенными кольцами, никакая прямая их не разделит – это и показано в '
  'следующем разделе.')

# ---------- 4. нелинейный ----------
doc.add_paragraph('4. Нелинейный SVM', style='Heading 1')
P('Программа nonlinear_svm.py повторяет второй пример: данные в виде двух '
  'вложенных колец и ядро RBF. В отличие от первого примера, здесь набор данных '
  'не придумывается вручную, а генерируется функцией make_circles из '
  'scikit-learn.')

doc.add_paragraph('4.1. Данные', style='Heading 2')
P('Параметры генератора я взял свои, чтобы график отличался от картинки в '
  'методичке:')
P('circle_X, circle_y = datasets.make_circles(n_samples=280, factor=0.45, '
  'noise=0.07, random_state=21)', align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, size=11)
P('n_samples – общее количество точек, factor – отношение радиуса внутреннего '
  'кольца к внешнему (чем меньше, тем дальше кольца друг от друга), noise – '
  'разброс точек, random_state – фиксация случайности, чтобы при повторном '
  'запуске получались те же самые данные. В методичке было 300 точек и шум 0,05, '
  'у меня 280 точек и шум 0,07 – кольца получились чуть более «размазанными».')
P('На рисунке 3 показаны необработанные данные. Видно, что внешнее кольцо '
  '(фиолетовые точки) полностью окружает внутреннее (жёлтые), и провести между '
  'ними прямую невозможно – как ни поворачивай, линия пересечёт одно из колец.')
figure(os.path.join(FIGS, 'nonlinear_data.png'),
       'Рисунок 3 – Исходные данные make_circles (280 точек)')

doc.add_paragraph('4.2. Код программы', style='Heading 2')
P('Текст программы приведён в листинге 2. Предварительная обработка данных здесь '
  'не нужна, поэтому обучение начинается сразу после генерации выборки.')
listing(os.path.join(BASE, 'nonlinear_svm.py'),
        'Листинг 2 – Нелинейный SVM с ядром RBF (файл nonlinear_svm.py)')
P('Основная сложность в этом примере – не обучение модели, а рисование границы. '
  'У линейного SVM граница – прямая, её можно посчитать по двум точкам, а у RBF '
  'граница кривая, и хранится она неявно. Поэтому написана отдельная функция '
  'plot_decision_boundary, которая работает так:')
bullet('берёт текущие границы осей графика;')
bullet('строит по ним сетку 30 на 30 точек (np.meshgrid);')
bullet('превращает сетку в матрицу координат xy и для каждой точки вызывает '
       'model.decision_function, то есть значение w · x + b;')
bullet('рисует линию уровня P = 0 функцией ax.contour – это и есть граница, где '
       'модель меняет решение.')
P('Размер сетки 30 выбран как в методичке: граница получается достаточно '
  'гладкой, но функция считается быстро. Если поставить 200, линия станет ровнее, '
  'а рисование заметно медленнее.')
P('Второй момент – опорные векторы. Они хранятся в атрибуте support_vectors_ и '
  'выводятся на график пустыми кружками, чтобы точки под ними было видно.')

doc.add_paragraph('4.3. Результат работы', style='Heading 2')
P('Модель с ядром RBF обучилась на всех 280 точках и разложила их без ошибок: '
  'точность на обучающей выборке 1,0000. Опорных векторов получилось 35 из 280 – '
  'это точки, которые лежат близко к границе между кольцами. Все остальные точки '
  'на границу не влияют, что для SVM и характерно.')
P('На рисунке 4 видно, что граница решения получилась замкнутой кривой и прошла '
  'как раз в промежутке между кольцами. Кружками обведены опорные векторы – '
  'почти все они стоят вдоль этой кривой, отдельные точки попали внутрь из-за '
  'шума.')
figure(os.path.join(FIGS, 'nonlinear_boundary.png'),
       'Рисунок 4 – Граница решения нелинейного SVM и опорные векторы')
P('Отдельно стоит сказать про честность такой оценки. Точность 100 % получена на '
  'тех же данных, на которых модель обучалась, и это не значит, что на новых '
  'точках она будет идеальной. Для нормальной оценки выборку делят на обучающую и '
  'тестовую части (train_test_split), но в учебном примере этого не делают, и я '
  'оставил как в методичке. Если делить, точность на тесте будет ниже – '
  'ориентировочно 97–99 %, потому что часть точек из-за шума лежит не на своей '
  'стороне границы.')

doc.add_paragraph('4.4. Сравнение ядер', style='Heading 2')
P('В методичке сказано, что вместо RBF можно попробовать полиномиальное ядро и '
  'сравнить результат. Я обучил на тех же данных четыре модели с разными ядрами '
  'при одинаковом C = 1,0 и свёл результаты в таблицу 2.')
caption('Таблица 2 – Точность разных ядер на данных make_circles')
t2 = doc.add_table(rows=5, cols=3)
t2.style = 'Table Grid'
t2.alignment = WD_TABLE_ALIGNMENT.CENTER
head2 = ['Ядро', 'Точность на обучающей выборке', 'Опорных векторов']
data2 = [
    ('linear', '0,5821', '280'),
    ('poly, degree = 3', '0,7036', '275'),
    ('rbf', '1,0000', '35'),
    ('sigmoid', '0,5750', '168'),
]
for j, text in enumerate(head2):
    cell = t2.rows[0].cells[j]
    cell.text = ''
    par = cell.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.0
    r = par.add_run(text)
    r.bold = True
    r.font.size = Pt(11)
for i, row in enumerate(data2, start=1):
    for j, val in enumerate(row):
        cell = t2.rows[i].cells[j]
        cell.text = ''
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        par.add_run(val).font.size = Pt(11)

sp2 = P('', indent=0)
sp2.paragraph_format.space_after = Pt(6)

P('Результат предсказуемый. Линейное ядро на кольцах даёт чуть больше 58 % – это '
  'уровень «кидай монетку», потому что прямая режет оба кольца пополам, и все '
  '280 точек становятся опорными. Полиномиальное ядро третьей степени справляется '
  'лучше (70 %), но всё равно путает внутреннее кольцо с внешним. Сигмоидное ядро '
  'на этих данных работает хуже всех и в примерах для классификации почти не '
  'используется – в методичке про него так и написано.')
P('На рисунке 5 показана граница для полиномиального ядра: она изогнулась, но '
  'замкнутого кольца не образовала, поэтому часть точек внешнего кольца попала в '
  'ту же область, что и внутреннее. Ядро RBF за счёт расстояния между точками '
  'строит именно окружность, поэтому и даёт 100 %.')
figure(os.path.join(FIGS, 'nonlinear_poly.png'),
       'Рисунок 5 – Граница решения для полиномиального ядра (degree = 3)',
       width=12)

# ---------- 5. заключение ----------
doc.add_paragraph('5. Заключение', style='Heading 1')
P('В работе я повторил оба примера из методички, но отдельными программами и на '
  'своих данных. Линейный SVM обучен на 14 придуманных точках: он провёл прямую '
  'y = −0,308·x + 6,717, правильно разложил все точки, а опорными векторами стали '
  'всего три из них. Нелинейный SVM обучен на 280 точках из make_circles: с ядром '
  'RBF граница получилась замкнутой кривой между кольцами, точность на обучающей '
  'выборке 100 %, опорных векторов 35.')
P('Главное, что я понял по ходу работы: разница между линейным и нелинейным SVM '
  'не в самой модели, а в ядре. Логика обучения одна и та же – максимизировать '
  'зазор и штрафовать ошибки параметром C. Линейное ядро просто считает скалярное '
  'произведение признаков и всегда даёт прямую (гиперплоскость), а RBF сравнивает '
  'точки по расстоянию и позволяет границе изгибаться. Поэтому одна и та же '
  'программа на данных-кольцах даёт 58 % с линейным ядром и 100 % с RBF.')
P('Из недостатков метода, с которыми я столкнулся на практике: SVM не выдаёт '
  'вероятности класса (только решение и его «уверенность» через '
  'decision_function), а результат сильно зависит от C и gamma. Подбирать их на '
  'глаз нельзя – нужен перебор по сетке. Кроме того, при большом числе точек '
  'обучение заметно медленнее, чем у линейных моделей.')
P('Обе программы запускаются из папки svm командой python linear_svm.py и python '
  'nonlinear_svm.py, графики сохраняются в папку figs.')

# ---------- источники ----------
doc.add_paragraph('Список использованных источников', style='Heading 1')
for text in [
    'Методические материалы по теме «SVM метод опорных векторов» (файл задания).',
    'Support Vector Machines // scikit-learn documentation. URL: '
    'https://scikit-learn.org/stable/modules/svm.html (дата обращения: 27.11.2026).',
    'sklearn.svm.SVC // scikit-learn documentation. URL: '
    'https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html '
    '(дата обращения: 27.11.2026).',
    'sklearn.datasets.make_circles // scikit-learn documentation. URL: '
    'https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_circles.html '
    '(дата обращения: 27.11.2026).',
    'Matplotlib documentation. URL: https://matplotlib.org/stable/ '
    '(дата обращения: 27.11.2026).',
    'Документация NumPy. URL: https://numpy.org/doc/ (дата обращения: 27.11.2026).',
]:
    P(text, align=WD_ALIGN_PARAGRAPH.LEFT)

doc.save(OUT)
print('saved:', OUT)

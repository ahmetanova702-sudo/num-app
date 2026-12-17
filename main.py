import math
import flet as ft
import flet.canvas as cv

def calc_errors_all(exact: float, approx: float, x: float, ex: float, y: float, ey: float):
    abs_e = abs(exact - approx)
    rel_e = (abs_e / abs(exact)) * 100 if exact != 0 else 0
    okr = round(approx, 2)
    usech = math.trunc(approx * 100) / 100

    s_val, s_err = x + y, ex + ey
    r_val, r_err = x - y, ex + ey
    m_val, m_err = x * y, abs(x) * ey + abs(y) * ex + ex * ey
    d_val = x / y if y != 0 else 0
    d_err = (ex + abs(d_val) * ey) / (abs(y) - ey) if (abs(y) - ey) != 0 else 0

    return (
        f"1. ОЦЕНКА ПОГРЕШНОСТИ:\n"
        f"  • Абсолютная: Δ = |{exact} - {approx}| = {abs_e:.5f}\n"
        f"  • Относительная: δ = ({abs_e:.5f} / |{exact}|)·100% = {rel_e:.3f}%\n\n"
        f"2. ОКРУГЛЕНИЕ И УСЕЧЕНИЕ (до 2 знаков):\n"
        f"  • Округление: {okr} (погрешность Δ = {abs(approx - okr):.4f})\n"
        f"  • Усечение: {usech} (погрешность Δ = {abs(approx - usech):.4f})\n\n"
        f"3. АРИФМЕТИКА ПРИБЛИЖЕННЫХ ЧИСЕЛ:\n"
        f"  • Сумма (X + Y): {s_val:.4f} ± {s_err:.4f}\n"
        f"  • Разность (X - Y): {r_val:.4f} ± {r_err:.4f}\n"
        f"  • Произведение (X · Y): {m_val:.4f} ± {m_err:.4f}\n"
        f"  • Частное (X / Y): {d_val:.4f} ± {d_err:.4f}"
    )

def eval_f(expr: str, x: float) -> float:
    return eval(expr, {"__builtins__": {}}, vars(math) | {"x": x})

def eval_df(expr: str, x: float, h: float = 1e-6) -> float:
    return (eval_f(expr, x + h) - eval_f(expr, x - h)) / (2 * h)

def is_cont(expr: str, a: float, b: float) -> bool:
    py, step = None, (b - a) / 300
    for i in range(301):
        try:
            y = eval_f(expr, a + i * step)
            if not math.isfinite(y) or (py is not None and abs(y - py) > 50):
                return False
            py = y
        except Exception:
            return False
    return a < b

def solve_all_roots_detailed(expr: str, a: float, b: float, step: float):
    if a >= b or step <= 0:
        return "Ошибка: проверьте, что a < b и Шаг > 0!", [], [], []
    if not is_cont(expr, a, b):
        return "Непрерывность: Нет (обнаружен разрыв на интервале)", [], [], []

    xs, ys = [], []
    x = a
    tab_lines = ["ТАБУЛИРОВАНИЕ ФУНКЦИИ:"]
    while x <= b + 1e-9:
        rx = round(x, 4)
        ry = round(eval_f(expr, x), 4)
        xs.append(rx)
        ys.append(ry)
        tab_lines.append(f"  x = {rx:7.4f}  |  f(x) = {ry:8.4f}")
        x += step

    ints, roots, tangents = [], [], []
    bis_logs = ["МЕТОД ПОЛОВИННОГО ДЕЛЕНИЯ (ДИХОТОМИИ):"]
    ch_logs = ["МЕТОД ХОРД:"]
    new_logs = ["МЕТОД НЬЮТОНА (КАСАТЕЛЬНЫХ):"]

    for (x1, y1), (x2, y2) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if abs(y1) < 1e-9:
            r_exact = round(x1, 3)
            roots.append(r_exact)
            msg = f"=== Точный корень при табулировании: x = {r_exact} ==="
            bis_logs.append(msg); ch_logs.append(msg); new_logs.append(msg)
        elif y1 * y2 < 0:
            ints.append((x1, x2))
            head = f"\n=== Отрезок локализации [{x1}; {x2}] (f({x1})={y1}, f({x2})={y2}) ==="
            bis_logs.append(head); ch_logs.append(head); new_logs.append(head)

            # 1. Метод половинного деления
            l, r, it = x1, x2, 1
            while r - l > 0.001:
                m = (l + r) / 2
                fl, fm = eval_f(expr, l), eval_f(expr, m)
                bis_logs.append(f"Шаг {it}: c = ({l:.4f} + {r:.4f})/2 = {m:.4f}; f(c) = {fm:.5f}")
                if abs(fm) < 1e-12:
                    l = r = m
                    break
                if fl * fm < 0:
                    bis_logs.append(f"  f(a)·f(c) < 0 -> b = {m:.4f}")
                    r = m
                else:
                    bis_logs.append(f"  f(a)·f(c) > 0 -> a = {m:.4f}")
                    l = m
                it += 1
            r_bis = round((l + r) / 2, 3)
            roots.append(r_bis)
            bis_logs.append(f"--> ИТОГ: корень x ≈ {r_bis}")

            # 2. Метод хорд
            l, r, it, prev = x1, x2, 1, x1
            c = x1
            while it < 100:
                fl, fr = eval_f(expr, l), eval_f(expr, r)
                if fr == fl:
                    break
                c = l - fl * (r - l) / (fr - fl)
                fc = eval_f(expr, c)
                ch_logs.append(f"Шаг {it}: c = {c:.4f}; f(c) = {fc:.5f}")
                if abs(fc) < 0.001 or abs(c - prev) < 0.001:
                    break
                if fl * fc < 0:
                    ch_logs.append(f"  f(a)·f(c) < 0 -> b = {c:.4f}")
                    r = c
                else:
                    ch_logs.append(f"  f(a)·f(c) > 0 -> a = {c:.4f}")
                    l = c
                prev, it = c, it + 1
            ch_logs.append(f"--> ИТОГ (метод хорд): корень x ≈ {round(c, 3)}")

            # 3. Метод Ньютона (касательных)
            xn = x1 + 0.15 * (x2 - x1)
            it = 1
            new_logs.append(f"Начальное приближение: x0 = {xn:.4f}")
            while it < 100:
                fx, dfx = eval_f(expr, xn), eval_df(expr, xn)
                if abs(dfx) < 1e-12:
                    new_logs.append("  Производная равна 0, остановка.")
                    break
                x_next = xn - fx / dfx
                if it == 1:
                    tangents.append((xn, fx, dfx))
                new_logs.append(f"Шаг {it}: x = {xn:.4f} - ({fx:.5f}/{dfx:.4f}) = {x_next:.4f}")
                if abs(x_next - xn) < 0.001 or abs(eval_f(expr, x_next)) < 0.001:
                    xn = x_next
                    break
                xn, it = x_next, it + 1
            new_logs.append(f"--> ИТОГ (метод Ньютона): корень x ≈ {round(xn, 3)}")

    summary = (
        f"Непрерывность на [{a}; {b}]: Да\n"
        f"Отрезки локализации: {[list(i) for i in ints]}\n"
        f"Найденные корни: {roots}\n"
        + "=" * 38 + "\n\n"
        + "\n".join(bis_logs) + "\n\n"
        + "=" * 38 + "\n\n"
        + "\n".join(ch_logs) + "\n\n"
        + "=" * 38 + "\n\n"
        + "\n".join(new_logs) + "\n\n"
        + "=" * 38 + "\n\n"
        + "\n".join(tab_lines)
    )
    return summary, ints, roots, tangents

def lagrange(xs, ys, x):
    res = 0.0
    for i in range(len(xs)):
        p = ys[i]
        for j in range(len(xs)):
            if i != j:
                p *= (x - xs[j]) / (xs[i] - xs[j])
        res += p
    return res

def newton_coeffs(xs, ys):
    n = len(xs)
    coef = list(ys)
    for j in range(1, n):
        for i in range(n - 1, j - 1, -1):
            coef[i] = (coef[i] - coef[i - 1]) / (xs[i] - xs[i - j])
    return coef

def newton_eval(xs, coef, x):
    res = coef[-1]
    for i in range(len(coef) - 2, -1, -1):
        res = res * (x - xs[i]) + coef[i]
    return res

def cubic_spline_coeffs(xs, ys):
    n = len(xs) - 1
    h = [xs[i + 1] - xs[i] for i in range(n)]
    alpha = [0.0] + [3 / h[i] * (ys[i + 1] - ys[i]) - 3 / h[i - 1] * (ys[i] - ys[i - 1]) for i in range(1, n)]
    l, mu, z = [1.0] + [0.0] * n, [0.0] * (n + 1), [0.0] * (n + 1)
    for i in range(1, n):
        l[i] = 2 * (xs[i + 1] - xs[i - 1]) - h[i - 1] * mu[i - 1]
        mu[i] = h[i] / l[i]
        z[i] = (alpha[i] - h[i - 1] * z[i - 1]) / l[i]
    l[n] = 1.0
    c, b, d = [0.0] * (n + 1), [0.0] * n, [0.0] * n
    for j in range(n - 1, -1, -1):
        c[j] = z[j] - mu[j] * c[j + 1]
        b[j] = (ys[j + 1] - ys[j]) / h[j] - h[j] * (c[j + 1] + 2 * c[j]) / 3
        d[j] = (c[j + 1] - c[j]) / (3 * h[j])
    return ys[:-1], b, c[:-1], d

def spline_eval(xs, coeffs, x):
    a, b, c, d = coeffs
    i = max(0, min(len(a) - 1, sum(1 for v in xs[1:-1] if x >= v)))
    dx = x - xs[i]
    return a[i] + b[i] * dx + c[i] * dx**2 + d[i] * dx**3

def solve_gauss(A, B):
    n = len(B)
    M = [row[:] + [B[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            for c in range(i, n + 1):
                M[r][c] -= f * M[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return x

def fit_poly(xs, ys, deg):
    m = deg + 1
    A = [[sum(x**(i + j) for x in xs) for j in range(m)] for i in range(m)]
    B = [sum(y * (x**i) for x, y in zip(xs, ys)) for i in range(m)]
    return solve_gauss(A, B)

def eval_poly(coefs, x):
    return sum(c * (x**i) for i, c in enumerate(coefs))

def fit_exp(xs, ys):
    if any(y <= 0 for y in ys):
        return None
    b0, b1 = fit_poly(xs, [math.log(y) for y in ys], 1)
    return math.exp(b0), b1

# Построение мобильного графика с подписями осей и отмеченными точками/корнями
def make_plot(title, series_list, min_x, max_x, min_y, max_y, markers=None):
    w, h = 330, 215
    pad_l, pad_r, pad_t, pad_b = 36, 14, 14, 24
    dx = (max_x - min_x) or 1
    dy = (max_y - min_y) or 1

    def to_px(vx, vy):
        px = pad_l + ((vx - min_x) / dx) * (w - pad_l - pad_r)
        py = h - pad_b - ((vy - min_y) / dy) * (h - pad_t - pad_b)
        return px, py

    shapes = [
        cv.Rect(0, 0, w, h, paint=ft.Paint(color=ft.Colors.WHITE, style=ft.PaintingStyle.FILL)),
        cv.Rect(
            pad_l, pad_t, w - pad_l - pad_r, h - pad_t - pad_b,
            paint=ft.Paint(color=ft.Colors.GREY_400, style=ft.PaintingStyle.STROKE, stroke_width=1)
        ),
    ]

    # Сетка и подписи чисел на осях X и Y
    txt_style = ft.TextStyle(size=9, color=ft.Colors.GREY_700)
    for k in range(5):
        gx = min_x + k * dx / 4
        px, _ = to_px(gx, min_y)
        shapes.append(cv.Line(px, pad_t, px, h - pad_b, paint=ft.Paint(color=ft.Colors.GREY_200, stroke_width=1)))
        shapes.append(cv.Text(px - 10, h - pad_b + 4, f"{gx:.1f}", style=txt_style))

        gy = min_y + k * dy / 4
        _, py = to_px(min_x, gy)
        shapes.append(cv.Line(pad_l, py, w - pad_r, py, paint=ft.Paint(color=ft.Colors.GREY_200, stroke_width=1)))
        shapes.append(cv.Text(2, py - 5, f"{gy:.1f}", style=txt_style))

    # Главные оси X=0 и Y=0
    if min_y <= 0 <= max_y:
        _, y0 = to_px(min_x, 0)
        shapes.append(cv.Line(pad_l, y0, w - pad_r, y0, paint=ft.Paint(color=ft.Colors.BLACK, stroke_width=1.1)))
    if min_x <= 0 <= max_x:
        x0, _ = to_px(0, min_y)
        shapes.append(cv.Line(x0, pad_t, x0, h - pad_b, paint=ft.Paint(color=ft.Colors.BLACK, stroke_width=1.1)))

    # Линии и кривые
    for pts, color, dots_only in series_list:
        paint = ft.Paint(color=color, stroke_width=2.2, style=ft.PaintingStyle.STROKE)
        dot_paint = ft.Paint(color=color, style=ft.PaintingStyle.FILL)
        if dots_only:
            for vx, vy in pts:
                px, py = to_px(vx, vy)
                shapes.append(cv.Circle(px, py, 3.8, paint=dot_paint))
        else:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                if min_y - dy <= y1 <= max_y + dy and min_y - dy <= y2 <= max_y + dy:
                    px1, py1 = to_px(x1, y1)
                    px2, py2 = to_px(x2, y2)
                    shapes.append(cv.Line(px1, py1, px2, py2, paint=paint))

    # Отмеченные точки (корни, точки касания) с текстовыми подписями
    if markers:
        for mx, my, mcolor, mlabel in markers:
            px, py = to_px(mx, my)
            shapes.append(cv.Circle(px, py, 4.5, paint=ft.Paint(color=mcolor, style=ft.PaintingStyle.FILL)))
            if mlabel:
                shapes.append(
                    cv.Text(
                        px - 14, py - 15, mlabel,
                        style=ft.TextStyle(size=10, weight=ft.FontWeight.BOLD, color=mcolor)
                    )
                )

    return ft.Container(
        content=ft.Column([
            ft.Text(title, size=13, weight=ft.FontWeight.BOLD),
            cv.Canvas(shapes=shapes, width=w, height=h),
        ], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        alignment=ft.Alignment.CENTER,
        border=ft.Border.all(1, ft.Colors.GREY_300),
        border_radius=8,
        padding=6,
        bgcolor=ft.Colors.WHITE,
    )

def main(page: ft.Page):
    page.title = "Справочник численных методов"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO

    # --- 1. ПОГРЕШНОСТИ ---
    e_tochn = ft.TextField(label="Точное значение", value="3.1415", dense=True)
    e_pribl = ft.TextField(label="Приближенное значение", value="3.14", dense=True)
    e_x = ft.TextField(label="Число X", value="12.0", dense=True, expand=True)
    e_ex = ft.TextField(label="Погр. ΔX", value="0.1", dense=True, expand=True)
    e_y = ft.TextField(label="Число Y", value="4.0", dense=True, expand=True)
    e_ey = ft.TextField(label="Погр. ΔY", value="0.1", dense=True, expand=True)
    out_err = ft.Text(size=13, selectable=True)

    def run_err(e):
        try:
            out_err.value = calc_errors_all(
                float(e_tochn.value), float(e_pribl.value),
                float(e_x.value), float(e_ex.value), float(e_y.value), float(e_ey.value)
            )
        except Exception as ex:
            out_err.value = f"Ошибка ввода: {ex}"
        page.update()

    view_err = ft.Column([
        ft.Text("1. Теория погрешностей", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Δ = |x - x*|,  δ = (Δ / |x|) · 100%", italic=True, color=ft.Colors.BLUE_700),
        e_tochn, e_pribl,
        ft.Row([e_x, e_ex]),
        ft.Row([e_y, e_ey]),
        ft.Button("Рассчитать", on_click=run_err, icon=ft.Icons.CALCULATE),
        ft.Container(out_err, padding=10, bgcolor=ft.Colors.GREY_100, border_radius=8)
    ])

    # --- 2. ПРОИЗВОДНАЯ ---
    d_expr = ft.TextField(label="Функция f(x)", value="x**2 + 3*x", dense=True)
    d_x = ft.TextField(label="Точка x0", value="2.0", dense=True, expand=True)
    d_a = ft.TextField(label="От a", value="-4", dense=True, expand=True)
    d_b = ft.TextField(label="До b", value="4", dense=True, expand=True)
    out_diff = ft.Text(size=14, weight=ft.FontWeight.BOLD, selectable=True)
    chart_diff_box = ft.Container()

    def run_diff(e):
        try:
            expr = d_expr.value
            x0, a, b = float(d_x.value), float(d_a.value), float(d_b.value)
            fx, dfx = eval_f(expr, x0), eval_df(expr, x0)
            out_diff.value = f"f({x0}) = {fx:.4f}   |   f'({x0}) = {dfx:.4f}"

            pts_f, pts_df = [], []
            for i in range(51):
                vx = a + i * (b - a) / 50
                pts_f.append((vx, eval_f(expr, vx)))
                pts_df.append((vx, eval_df(expr, vx)))
            all_y = [p[1] for p in pts_f + pts_df]
            chart_diff_box.content = make_plot(
                "Синий — f(x), Красный — f'(x)",
                [(pts_f, ft.Colors.BLUE, False), (pts_df, ft.Colors.RED, False)],
                a, b, min(all_y) - 1, max(all_y) + 1,
                markers=[(x0, fx, ft.Colors.BLUE, f"f({x0})={fx:.1f}"), (x0, dfx, ft.Colors.RED, f"f'={dfx:.1f}")]
            )
        except Exception as ex:
            out_diff.value = f"Ошибка: {ex}"
        page.update()

    view_diff = ft.Column([
        ft.Text("2. Производная и график", size=20, weight=ft.FontWeight.BOLD),
        d_expr,
        ft.Row([d_x, d_a, d_b]),
        ft.Button("Вычислить и построить", on_click=run_diff, icon=ft.Icons.SHOW_CHART),
        out_diff,
        chart_diff_box
    ])

    # --- 3. КОРНИ УРАВНЕНИЙ (3 ГРАФИКА + ПОШАГОВОЕ РЕШЕНИЕ) ---
    r_expr = ft.TextField(label="Уравнение f(x) = 0", value="x**3 - 6*x**2 + 11*x - 6", dense=True)
    r_a = ft.TextField(label="a", value="0", dense=True, expand=True)
    r_b = ft.TextField(label="b", value="4", dense=True, expand=True)
    r_step = ft.TextField(label="Шаг", value="0.3", dense=True, expand=True)
    out_roots = ft.Text(size=12, font_family="monospace", selectable=True)
    charts_roots_col = ft.Column(spacing=10)

    def run_roots(e):
        try:
            expr = r_expr.value
            a, b, step = float(r_a.value), float(r_b.value), float(r_step.value)
            summary, ints, roots, tangents = solve_all_roots_detailed(expr, a, b, step)
            out_roots.value = summary

            pts_f = [(a + i * (b - a) / 80, eval_f(expr, a + i * (b - a) / 80)) for i in range(81)]
            all_y = [p[1] for p in pts_f]
            min_y, max_y = min(all_y) - 1, max(all_y) + 1

            # Зеленые точки корней с подписями x=...
            root_markers = [(r, 0.0, ft.Colors.GREEN_700, f"x={r}") for r in roots]

            # 1-й график: Функция и отмеченные корни
            plot1 = make_plot(
                "1. График функции и корни",
                [(pts_f, ft.Colors.BLUE, False)],
                a, b, min_y, max_y,
                markers=root_markers
            )

            # 2-й график: Метод хорд
            chord_series = [(pts_f, ft.Colors.BLUE, False)]
            for x1, x2 in ints:
                y1, y2 = eval_f(expr, x1), eval_f(expr, x2)
                chord_series.append(([(x1, y1), (x2, y2)], ft.Colors.RED, False))
                chord_series.append(([(x1, 0), (x1, y1)], ft.Colors.RED_200, False))
                chord_series.append(([(x2, 0), (x2, y2)], ft.Colors.RED_200, False))

            plot2 = make_plot(
                "2. Метод хорд (красные отрезки)",
                chord_series,
                a, b, min_y, max_y,
                markers=root_markers
            )

            # 3-й график: Метод касательных (Ньютона)
            tan_series = [(pts_f, ft.Colors.BLUE, False)]
            tan_markers = list(root_markers)
            span = (b - a) * 0.22
            for x0, y0, dfx in tangents:
                tx1, tx2 = x0 - span, x0 + span
                ty1, ty2 = y0 + dfx * (tx1 - x0), y0 + dfx * (tx2 - x0)
                tan_series.append(([(tx1, ty1), (tx2, ty2)], ft.Colors.ORANGE_700, False))
                tan_series.append(([(x0, 0), (x0, y0)], ft.Colors.GREY_500, False))
                tan_markers.append((x0, y0, ft.Colors.RED, "A"))

            plot3 = make_plot(
                "3. Метод касательных (Ньютона)",
                tan_series,
                a, b, min_y, max_y,
                markers=tan_markers
            )

            charts_roots_col.controls = [plot1, plot2, plot3]
        except Exception as ex:
            out_roots.value = f"Ошибка: {ex}"
            charts_roots_col.controls = []
        page.update()

    view_roots = ft.Column([
        ft.Text("3. Корни уравнений", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Половинное деление, метод хорд и касательных", italic=True, color=ft.Colors.BLUE_700),
        r_expr,
        ft.Row([r_a, r_b, r_step]),
        ft.Button("Найти корни и построить", on_click=run_roots, icon=ft.Icons.SEARCH),
        charts_roots_col,
        ft.Text("Подробный пошаговый расчет:", size=15, weight=ft.FontWeight.BOLD),
        ft.Container(out_roots, padding=10, bgcolor=ft.Colors.GREY_100, border_radius=8)
    ])

    # --- 4. ИНТЕРПОЛЯЦИЯ И ЭКСТРАПОЛЯЦИЯ ---
    i_xs = ft.TextField(label="Узлы X (через запятую)", value="1, 2, 3, 4, 5", dense=True)
    i_ys = ft.TextField(label="Значения Y (через запятую)", value="2.1, 4.3, 8.9, 16.2, 31.5", dense=True)
    i_xi = ft.TextField(label="x (интерп.)", value="2.5", dense=True, expand=True)
    i_xe = ft.TextField(label="x (экстрап.)", value="6.0", dense=True, expand=True)
    out_interp = ft.Text(size=13, selectable=True)
    chart_interp_box = ft.Container()

    def run_interp(e):
        try:
            xs = [float(v) for v in i_xs.value.replace(";", ",").split(",") if v.strip()]
            ys = [float(v) for v in i_ys.value.replace(";", ",").split(",") if v.strip()]
            xi, xe = float(i_xi.value), float(i_xe.value)
            pairs = sorted(zip(xs, ys))
            xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]

            nc = newton_coeffs(xs, ys)
            sc = cubic_spline_coeffs(xs, ys)
            lin_c = fit_poly(xs, ys, 1)
            pol_c = fit_poly(xs, ys, 2)
            exp_c = fit_exp(xs, ys)

            yi_lag = lagrange(xs, ys, xi)
            yi_new = newton_eval(xs, nc, xi)
            yi_spl = spline_eval(xs, sc, xi)
            ye_lin = eval_poly(lin_c, xe)
            ye_pol = eval_poly(pol_c, xe)

            exp_txt = (
                f"y = {exp_c[0]:.4f}·e^({exp_c[1]:.4f}x) -> y({xe}) = {exp_c[0] * math.exp(exp_c[1] * xe):.4f}"
                if exp_c else "недопустимо (есть Y <= 0)"
            )
            out_interp.value = (
                f"1. ИНТЕРПОЛЯЦИЯ в точке x* = {xi}:\n"
                f"  • Полином Лагранжа: L({xi}) = {yi_lag:.5f}\n"
                f"  • Полином Ньютона: N({xi}) = {yi_new:.5f}\n"
                f"    (раздел. разности: {[round(c, 3) for c in nc]})\n"
                f"  • Кубический сплайн: S({xi}) = {yi_spl:.5f}\n\n"
                f"2. ЭКСТРАПОЛЯЦИЯ (прогноз) в x* = {xe}:\n"
                f"  • Линейная: y = {lin_c[1]:.4f}x + ({lin_c[0]:.4f}) -> {ye_lin:.5f}\n"
                f"  • Полиномиальная (2 ст.): y = {pol_c[2]:.4f}x² + ({pol_c[1]:.4f})x + ({pol_c[0]:.4f}) -> {ye_pol:.5f}\n"
                f"  • Экспоненциальная: {exp_txt}"
            )

            x_min, x_max = min(xs[0], xi, xe), max(xs[-1], xi, xe)
            pts_spl = [(xs[0] + k * (xs[-1] - xs[0]) / 40, spline_eval(xs, sc, xs[0] + k * (xs[-1] - xs[0]) / 40)) for k in range(41)]
            pts_pol = [(x_min + k * (x_max - x_min) / 40, eval_poly(pol_c, x_min + k * (x_max - x_min) / 40)) for k in range(41)]
            pts_nodes = list(zip(xs, ys))
            all_y = [p[1] for p in pts_spl + pts_pol + pts_nodes]

            chart_interp_box.content = make_plot(
                "Фиолетовый — сплайн, Оранжевый — прогноз",
                [(pts_spl, ft.Colors.PURPLE, False), (pts_pol, ft.Colors.ORANGE, False), (pts_nodes, ft.Colors.BLACK, True)],
                x_min, x_max, min(all_y) - 1, max(all_y) + 1,
                markers=[
                    (xi, yi_spl, ft.Colors.RED, f"x*={xi}"),
                    (xe, ye_pol, ft.Colors.BLUE, f"x*={xe}")
                ]
            )
        except Exception as ex:
            out_interp.value = f"Ошибка: {ex}"
        page.update()

    view_interp = ft.Column([
        ft.Text("4. Интерполяция и Экстраполяция", size=20, weight=ft.FontWeight.BOLD),
        i_xs, i_ys,
        ft.Row([i_xi, i_xe]),
        ft.Button("Рассчитать", on_click=run_interp, icon=ft.Icons.TIMELINE),
        chart_interp_box,
        ft.Container(out_interp, padding=10, bgcolor=ft.Colors.GREY_100, border_radius=8)
    ])

    run_err(None)
    run_diff(None)
    run_roots(None)
    run_interp(None)

    body = ft.Container(content=view_err, padding=15)
    views = [view_err, view_diff, view_roots, view_interp]

    def on_nav(e):
        body.content = views[e.control.selected_index]
        page.update()

    page.navigation_bar = ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.CALCULATE, label="Погрешности"),
            ft.NavigationBarDestination(icon=ft.Icons.FUNCTIONS, label="Производная"),
            ft.NavigationBarDestination(icon=ft.Icons.SHOW_CHART, label="Корни"),
            ft.NavigationBarDestination(icon=ft.Icons.TIMELINE, label="Интерпол."),
        ],
        on_change=on_nav
    )
    page.add(body)

ft.run(main)

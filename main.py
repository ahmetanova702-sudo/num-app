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
        f"• Абсолютная погрешность: Δ = {abs_e:.5f}\n"
        f"• Относительная погрешность: δ = {rel_e:.3f}%\n"
        f"• Округление: {okr} (Δ = {abs(approx - okr):.4f})\n"
        f"• Усечение: {usech} (Δ = {abs(approx - usech):.4f})\n\n"
        f"Арифметика приближенных чисел:\n"
        f"• Сумма: {s_val:.4f} ± {s_err:.4f}\n"
        f"• Разность: {r_val:.4f} ± {r_err:.4f}\n"
        f"• Произведение (Площадь): {m_val:.4f} ± {m_err:.4f}\n"
        f"• Частное: {d_val:.4f} ± {d_err:.4f}"
    )

def eval_f(expr: str, x: float) -> float:
    return eval(expr, {"__builtins__": {}}, vars(math) | {"x": x})

def eval_df(expr: str, x: float, h: float = 1e-6) -> float:
    return (eval_f(expr, x + h) - eval_f(expr, x - h)) / (2 * h)

def solve_all_roots(expr: str, a: float, b: float, step: float):
    xs, ys = [], []
    x = a
    while x <= b + 1e-9:
        xs.append(round(x, 4))
        ys.append(eval_f(expr, x))
        x += step

    logs = []
    for (x1, y1), (x2, y2) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if abs(y1) < 1e-9:
            logs.append(f"Точный корень при табулировании: x = {x1}")
        elif y1 * y2 < 0:
            l, r = x1, x2
            while r - l > 0.001:
                m = (l + r) / 2
                if eval_f(expr, l) * eval_f(expr, m) < 0: r = m
                else: l = m
            r_bis = round((l + r) / 2, 4)

            l, r, c = x1, x2, x1
            for _ in range(100):
                fl, fr = eval_f(expr, l), eval_f(expr, r)
                if fr == fl: break
                c = l - fl * (r - l) / (fr - fl)
                fc = eval_f(expr, c)
                if abs(fc) < 0.001: break
                if fl * fc < 0: r = c
                else: l = c
            r_ch = round(c, 4)

            xn = (x1 + x2) / 2
            for _ in range(100):
                dfx = eval_df(expr, xn)
                if abs(dfx) < 1e-12: break
                x_next = xn - eval_f(expr, xn) / dfx
                if abs(x_next - xn) < 0.001: xn = x_next; break
                xn = x_next
            r_new = round(xn, 4)

            logs.append(
                f"Отрезок [{x1}; {x2}]:\n"
                f"  • Половинное деление: x ≈ {r_bis}\n"
                f"  • Метод хорд: x ≈ {r_ch}\n"
                f"  • Метод Ньютона: x ≈ {r_new}"
            )
    return "\n\n".join(logs) if logs else "На заданном интервале корни не найдены."

def lagrange(xs, ys, x):
    res = 0.0
    for i in range(len(xs)):
        p = ys[i]
        for j in range(len(xs)):
            if i != j: p *= (x - xs[j]) / (xs[i] - xs[j])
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
            for c in range(i, n + 1): M[r][c] -= f * M[i][c]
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
    if any(y <= 0 for y in ys): return None
    b0, b1 = fit_poly(xs, [math.log(y) for y in ys], 1)
    return math.exp(b0), b1

def make_plot(series_list, min_x, max_x, min_y, max_y):
    w, h = 320, 200
    pad = 22
    dx = (max_x - min_x) or 1
    dy = (max_y - min_y) or 1

    def to_px(vx, vy):
        px = pad + ((vx - min_x) / dx) * (w - 2 * pad)
        py = h - pad - ((vy - min_y) / dy) * (h - 2 * pad)
        return px, py

    shapes = [
        cv.Rect(0, 0, w, h, paint=ft.Paint(color=ft.Colors.WHITE, style=ft.PaintingStyle.FILL)),
        cv.Rect(pad, pad, w - 2 * pad, h - 2 * pad, paint=ft.Paint(color=ft.Colors.GREY_400, style=ft.PaintingStyle.STROKE, stroke_width=1)),
    ]

    if min_y <= 0 <= max_y:
        _, y0 = to_px(min_x, 0)
        shapes.append(cv.Line(pad, y0, w - pad, y0, paint=ft.Paint(color=ft.Colors.GREY_500, stroke_width=1)))
    if min_x <= 0 <= max_x:
        x0, _ = to_px(0, min_y)
        shapes.append(cv.Line(x0, pad, x0, h - pad, paint=ft.Paint(color=ft.Colors.GREY_500, stroke_width=1)))

    for pts, color, dots_only in series_list:
        paint = ft.Paint(color=color, stroke_width=2.2, style=ft.PaintingStyle.STROKE)
        dot_paint = ft.Paint(color=color, style=ft.PaintingStyle.FILL)
        if dots_only:
            for vx, vy in pts:
                px, py = to_px(vx, vy)
                shapes.append(cv.Circle(px, py, 3.5, paint=dot_paint))
        else:
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                px1, py1 = to_px(x1, y1)
                px2, py2 = to_px(x2, y2)
                shapes.append(cv.Line(px1, py1, px2, py2, paint=paint))

    return ft.Container(
        content=cv.Canvas(shapes=shapes, width=w, height=h),
        alignment=ft.Alignment.CENTER,
        border=ft.Border.all(1, ft.Colors.GREY_300),
        border_radius=8,
        padding=4,
    )

def main(page: ft.Page):
    page.title = "Справочник численных методов"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.scroll = ft.ScrollMode.AUTO

    e_tochn = ft.TextField(label="Точное значение", value="3.1415", dense=True)
    e_pribl = ft.TextField(label="Приближенное значение", value="3.14", dense=True)
    e_x = ft.TextField(label="Число X", value="12.0", dense=True, expand=True)
    e_ex = ft.TextField(label="Погр. ΔX", value="0.1", dense=True, expand=True)
    e_y = ft.TextField(label="Число Y", value="4.0", dense=True, expand=True)
    e_ey = ft.TextField(label="Погр. ΔY", value="0.1", dense=True, expand=True)
    out_err = ft.Text(size=14)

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

    d_expr = ft.TextField(label="Функция f(x)", value="x**2 + 3*x", dense=True)
    d_x = ft.TextField(label="Точка x0", value="2.0", dense=True, expand=True)
    d_a = ft.TextField(label="От a", value="-4", dense=True, expand=True)
    d_b = ft.TextField(label="До b", value="4", dense=True, expand=True)
    out_diff = ft.Text(size=14, weight=ft.FontWeight.BOLD)
    chart_diff_box = ft.Container()

    def run_diff(e):
        try:
            expr = d_expr.value
            x0, a, b = float(d_x.value), float(d_a.value), float(d_b.value)
            fx, dfx = eval_f(expr, x0), eval_df(expr, x0)
            out_diff.value = f"f({x0}) = {fx:.4f}   |   f'({x0}) = {dfx:.4f}"

            pts_f, pts_df = [], []
            for i in range(41):
                vx = a + i * (b - a) / 40
                pts_f.append((vx, eval_f(expr, vx)))
                pts_df.append((vx, eval_df(expr, vx)))
            all_y = [p[1] for p in pts_f + pts_df]
            chart_diff_box.content = make_plot(
                [(pts_f, ft.Colors.BLUE, False), (pts_df, ft.Colors.RED, False)],
                a, b, min(all_y) - 1, max(all_y) + 1
            )
        except Exception as ex:
            out_diff.value = f"Ошибка: {ex}"
        page.update()

    view_diff = ft.Column([
        ft.Text("2. Производная и график", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Синий — f(x), Красный — f'(x)", italic=True, color=ft.Colors.BLUE_700),
        d_expr,
        ft.Row([d_x, d_a, d_b]),
        ft.Button("Вычислить и построить", on_click=run_diff, icon=ft.Icons.SHOW_CHART),
        out_diff,
        chart_diff_box
    ])

    r_expr = ft.TextField(label="Уравнение f(x) = 0", value="x**3 - 6*x**2 + 11*x - 6", dense=True)
    r_a = ft.TextField(label="a", value="0", dense=True, expand=True)
    r_b = ft.TextField(label="b", value="4", dense=True, expand=True)
    r_step = ft.TextField(label="Шаг", value="0.3", dense=True, expand=True)
    out_roots = ft.Text(size=14)
    chart_roots_box = ft.Container()

    def run_roots(e):
        try:
            expr = r_expr.value
            a, b, step = float(r_a.value), float(r_b.value), float(r_step.value)
            out_roots.value = solve_all_roots(expr, a, b, step)

            pts_f = [(a + i * (b - a) / 50, eval_f(expr, a + i * (b - a) / 50)) for i in range(51)]
            all_y = [p[1] for p in pts_f]
            chart_roots_box.content = make_plot(
                [(pts_f, ft.Colors.BLUE, False)],
                a, b, min(all_y) - 1, max(all_y) + 1
            )
        except Exception as ex:
            out_roots.value = f"Ошибка: {ex}"
        page.update()

    view_roots = ft.Column([
        ft.Text("3. Корни уравнений", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Дихотомия, метод хорд и метод Ньютона", italic=True, color=ft.Colors.BLUE_700),
        r_expr,
        ft.Row([r_a, r_b, r_step]),
        ft.Button("Найти корни", on_click=run_roots, icon=ft.Icons.SEARCH),
        chart_roots_box,
        ft.Container(out_roots, padding=10, bgcolor=ft.Colors.GREY_100, border_radius=8)
    ])

    i_xs = ft.TextField(label="Узлы X (через запятую)", value="1, 2, 3, 4, 5", dense=True)
    i_ys = ft.TextField(label="Значения Y (через запятую)", value="2.1, 4.3, 8.9, 16.2, 31.5", dense=True)
    i_xi = ft.TextField(label="x (интерп.)", value="2.5", dense=True, expand=True)
    i_xe = ft.TextField(label="x (экстрап.)", value="6.0", dense=True, expand=True)
    out_interp = ft.Text(size=14)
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

            exp_txt = f"{exp_c[0] * math.exp(exp_c[1] * xe):.4f}" if exp_c else "недопустимо (Y<=0)"
            out_interp.value = (
                f"ИНТЕРПОЛЯЦИЯ в x* = {xi}:\n"
                f"  • Лагранж: {lagrange(xs, ys, xi):.4f}\n"
                f"  • Ньютон: {newton_eval(xs, nc, xi):.4f}\n"
                f"  • Кубический сплайн: {spline_eval(xs, sc, xi):.4f}\n\n"
                f"ЭКСТРАПОЛЯЦИЯ в x* = {xe}:\n"
                f"  • Линейная: {eval_poly(lin_c, xe):.4f}\n"
                f"  • Полиномиальная (2 ст.): {eval_poly(pol_c, xe):.4f}\n"
                f"  • Экспоненциальная: {exp_txt}"
            )

            x_min, x_max = min(xs[0], xi, xe), max(xs[-1], xi, xe)
            pts_spl = [(xs[0] + k * (xs[-1] - xs[0]) / 30, spline_eval(xs, sc, xs[0] + k * (xs[-1] - xs[0]) / 30)) for k in range(31)]
            pts_pol = [(x_min + k * (x_max - x_min) / 30, eval_poly(pol_c, x_min + k * (x_max - x_min) / 30)) for k in range(31)]
            pts_nodes = list(zip(xs, ys))
            all_y = [p[1] for p in pts_spl + pts_pol + pts_nodes]

            chart_interp_box.content = make_plot(
                [(pts_spl, ft.Colors.PURPLE, False), (pts_pol, ft.Colors.ORANGE, False), (pts_nodes, ft.Colors.BLACK, True)],
                x_min, x_max, min(all_y) - 1, max(all_y) + 1
            )
        except Exception as ex:
            out_interp.value = f"Ошибка: {ex}"
        page.update()

    view_interp = ft.Column([
        ft.Text("4. Интерполяция и Экстраполяция", size=20, weight=ft.FontWeight.BOLD),
        ft.Text("Фиолетовый — сплайн, Оранжевый — прогноз", italic=True, color=ft.Colors.BLUE_700),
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

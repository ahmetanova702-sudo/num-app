import math
import flet as ft
import flet.canvas as cv

# Палитра современного тёмного интерфейса
BG_PAGE = "#0B0F19"
BG_CARD = "#151B2B"
BG_INPUT = "#1E263D"
BORDER_COLOR = "#2B3654"
ACCENT_CYAN = "#38BDF8"
ACCENT_PURPLE = "#A855F7"
ACCENT_GREEN = "#10B981"
ACCENT_ORANGE = "#F59E0B"
ACCENT_RED = "#F43F5E"
TEXT_MAIN = "#F1F5F9"
TEXT_MUTED = "#94A3B8"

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

def eval_d2f(expr: str, x: float, h: float = 1e-4) -> float:
    return (eval_f(expr, x + h) - 2 * eval_f(expr, x) + eval_f(expr, x - h)) / (h * h)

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
        return "Ошибка: проверьте, что a < b и Шаг > 0!", []
    if not is_cont(expr, a, b):
        return "Непрерывность: Нет (обнаружен разрыв на интервале)", []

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

    root_blocks = []
    bis_logs = ["МЕТОД ПОЛОВИННОГО ДЕЛЕНИЯ (ДИХОТОМИИ):"]
    ch_logs = ["МЕТОД ХОРД:"]
    new_logs = ["МЕТОД НЬЮТОНА (КАСАТЕЛЬНЫХ):"]

    for (x1, y1), (x2, y2) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if abs(y1) < 1e-9:
            r_exact = round(x1, 3)
            msg = f"=== Точный корень при табулировании: x = {r_exact} ==="
            bis_logs.append(msg); ch_logs.append(msg); new_logs.append(msg)
            root_blocks.append({
                "interval": (x1 - 0.5, x1 + 0.5),
                "root": r_exact,
                "tan_steps": [],
                "chord_steps": []
            })
        elif y1 * y2 < 0:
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
            bis_logs.append(f"--> ИТОГ: корень x ≈ {r_bis}")

            # 2. Метод хорд
            l, r, it, prev = x1, x2, 1, x1
            c = x1
            chord_steps = []
            while it < 100:
                fl, fr = eval_f(expr, l), eval_f(expr, r)
                if fr == fl:
                    break
                c = l - fl * (r - l) / (fr - fl)
                fc = eval_f(expr, c)
                if it <= 3:
                    chord_steps.append((l, fl, r, fr, c, it))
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
            f1, d2f1 = eval_f(expr, x1), eval_d2f(expr, x1)
            f2, d2f2 = eval_f(expr, x2), eval_d2f(expr, x2)
            if f2 * d2f2 > 0:
                xn = x2
            elif f1 * d2f1 > 0:
                xn = x1
            else:
                xn = x2 if abs(f2) > abs(f1) else x1

            it = 1
            tan_steps = []
            new_logs.append(f"Начальное приближение: x0 = {xn:.4f}")
            while it < 100:
                fx, dfx = eval_f(expr, xn), eval_df(expr, xn)
                if abs(dfx) < 1e-12:
                    new_logs.append("  Производная равна 0, остановка.")
                    break
                x_next = xn - fx / dfx
                if it <= 3:
                    tan_steps.append((xn, fx, x_next, it))
                new_logs.append(f"Шаг {it}: x = {xn:.4f} - ({fx:.5f}/{dfx:.4f}) = {x_next:.4f}")
                if abs(x_next - xn) < 0.001 or abs(eval_f(expr, x_next)) < 0.001:
                    xn = x_next
                    break
                xn, it = x_next, it + 1
            new_logs.append(f"--> ИТОГ (метод Ньютона): корень x ≈ {round(xn, 3)}")

            root_blocks.append({
                "interval": (x1, x2),
                "root": r_bis,
                "tan_steps": tan_steps,
                "chord_steps": chord_steps
            })

    all_roots = [rb["root"] for rb in root_blocks]
    all_ints = [list(rb["interval"]) for rb in root_blocks]
    summary = (
        f"Непрерывность на [{a}; {b}]: Да\n"
        f"Отрезки локализации: {all_ints}\n"
        f"Найденные корни: {all_roots}\n"
        + "=" * 36 + "\n\n"
        + "\n".join(new_logs) + "\n\n"
        + "=" * 36 + "\n\n"
        + "\n".join(ch_logs) + "\n\n"
        + "=" * 36 + "\n\n"
        + "\n".join(bis_logs) + "\n\n"
        + "=" * 36 + "\n\n"
        + "\n".join(tab_lines)
    )
    return summary, root_blocks

def lagrange_detailed(xs, ys, x):
    res = 0.0
    steps = []
    for i in range(len(xs)):
        p = ys[i]
        num_str, den_str = [], []
        for j in range(len(xs)):
            if i != j:
                p *= (x - xs[j]) / (xs[i] - xs[j])
                num_str.append(f"({x}-{xs[j]})")
                den_str.append(f"({xs[i]}-{xs[j]})")
        res += p
        steps.append(f"  L_{i} = {ys[i]} · [{'·'.join(num_str)}] / [{'·'.join(den_str)}] = {p:.5f}")
    return res, steps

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

# Интерактивный график с безопасным перетаскиванием пальцем и зумом
def make_zoomable_plot(page, title, build_fn, base_bounds, subtitle=""):
    x1, x2, y1, y2 = base_bounds
    state = {
        "factor": 1.0,
        "cx": (x1 + x2) / 2,
        "cy": (y1 + y2) / 2,
    }
    canvas_holder = ft.Container()
    zoom_label = ft.Text("100%", size=11, color=ACCENT_CYAN, weight=ft.FontWeight.BOLD)

    w, h = 330, 230
    pad_l, pad_r, pad_t, pad_b = 38, 14, 16, 24
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    def get_current_bounds():
        f_zoom = state["factor"]
        hx = max(1e-4, ((x2 - x1) / 2) / f_zoom)
        hy = max(1e-4, ((y2 - y1) / 2) / f_zoom)
        cx, cy = state["cx"], state["cy"]
        return cx - hx, cx + hx, cy - hy, cy + hy

    def render():
        zoom_label.value = f"{int(round(state['factor'] * 100))}%"
        min_x, max_x, min_y, max_y = get_current_bounds()
        try:
            series_list, markers = build_fn(min_x, max_x, min_y, max_y)
        except Exception:
            series_list, markers = [], []

        dx = (max_x - min_x) or 1.0
        dy = (max_y - min_y) or 1.0

        def to_px(vx, vy):
            px = pad_l + ((vx - min_x) / dx) * plot_w
            py = h - pad_b - ((vy - min_y) / dy) * plot_h
            return px, py

        shapes = [
            cv.Rect(0, 0, w, h, paint=ft.Paint(color="#0F1422", style=ft.PaintingStyle.FILL)),
            cv.Rect(
                pad_l, pad_t, plot_w, plot_h,
                paint=ft.Paint(color=BORDER_COLOR, style=ft.PaintingStyle.STROKE, stroke_width=1)
            ),
        ]

        txt_style = ft.TextStyle(size=9, color=TEXT_MUTED)
        for k in range(5):
            gx = min_x + k * dx / 4
            px, _ = to_px(gx, min_y)
            shapes.append(cv.Line(px, pad_t, px, h - pad_b, paint=ft.Paint(color="#1C2438", stroke_width=1)))
            shapes.append(cv.Text(px - 10, h - pad_b + 4, f"{gx:.2f}" if dx < 2 else f"{gx:.1f}", style=txt_style))

            gy = min_y + k * dy / 4
            _, py = to_px(min_x, gy)
            shapes.append(cv.Line(pad_l, py, w - pad_r, py, paint=ft.Paint(color="#1C2438", stroke_width=1)))
            shapes.append(cv.Text(2, py - 5, f"{gy:.2f}" if dy < 2 else f"{gy:.1f}", style=txt_style))

        # Главные оси координат X=0 и Y=0
        if min_y <= 0 <= max_y:
            _, y0 = to_px(min_x, 0)
            shapes.append(cv.Line(pad_l, y0, w - pad_r, y0, paint=ft.Paint(color="#64748B", stroke_width=1.3)))
        if min_x <= 0 <= max_x:
            x0, _ = to_px(0, min_y)
            shapes.append(cv.Line(x0, pad_t, x0, h - pad_b, paint=ft.Paint(color="#64748B", stroke_width=1.3)))

        # Кривые и отрезки
        for pts, color, dots_only, width in series_list:
            paint = ft.Paint(color=color, stroke_width=width, style=ft.PaintingStyle.STROKE)
            dot_paint = ft.Paint(color=color, style=ft.PaintingStyle.FILL)
            if dots_only:
                for vx, vy in pts:
                    if math.isfinite(vx) and math.isfinite(vy) and min_x <= vx <= max_x and min_y <= vy <= max_y:
                        px, py = to_px(vx, vy)
                        shapes.append(cv.Circle(px, py, 4.2, paint=dot_paint))
            else:
                for (x1_p, y1_p), (x2_p, y2_p) in zip(pts, pts[1:]):
                    if not (math.isfinite(x1_p) and math.isfinite(y1_p) and math.isfinite(x2_p) and math.isfinite(y2_p)):
                        continue
                    if (min_x <= x1_p <= max_x or min_x <= x2_p <= max_x) and (min_y <= y1_p <= max_y or min_y <= y2_p <= max_y):
                        cx1 = max(min_x, min(max_x, x1_p))
                        cy1 = max(min_y, min(max_y, y1_p))
                        cx2 = max(min_x, min(max_x, x2_p))
                        cy2 = max(min_y, min(max_y, y2_p))
                        px1, py1 = to_px(cx1, cy1)
                        px2, py2 = to_px(cx2, cy2)
                        shapes.append(cv.Line(px1, py1, px2, py2, paint=paint))

        # Маркеры
        if markers:
            for mx, my, mcolor, mlabel, dy_txt in markers:
                if math.isfinite(mx) and math.isfinite(my) and min_x <= mx <= max_x and min_y <= my <= max_y:
                    px, py = to_px(mx, my)
                    shapes.append(cv.Circle(px, py, 4.5, paint=ft.Paint(color=mcolor, style=ft.PaintingStyle.FILL)))
                    if mlabel:
                        shapes.append(
                            cv.Text(
                                px - 10, py + dy_txt, mlabel,
                                style=ft.TextStyle(size=10, weight=ft.FontWeight.BOLD, color=mcolor)
                            )
                        )

        canvas_holder.content = cv.Canvas(shapes=shapes, width=w, height=h)

    # Блокируем скролл страницы на время перетаскивания графика пальцем
    def on_pan_start(e):
        page.scroll = None
        page.update()

    def on_pan_end(e):
        page.scroll = ft.ScrollMode.AUTO
        page.update()

    # Универсальное чтение дельты сдвига для Flet 1.x без ошибок атрибутов
    def on_pan_update(e):
        try:
            if hasattr(e, "local_delta") and e.local_delta is not None:
                ddx = float(e.local_delta.x)
                ddy = float(e.local_delta.y)
            else:
                ddx = float(getattr(e, "delta_x", 0.0) or 0.0)
                ddy = float(getattr(e, "delta_y", 0.0) or 0.0)

            min_x, max_x, min_y, max_y = get_current_bounds()
            dx = max_x - min_x
            dy = max_y - min_y
            state["cx"] -= (ddx / plot_w) * dx
            state["cy"] += (ddy / plot_h) * dy
            render()
            page.update()
        except Exception:
            pass

    def pan_left(e):
        min_x, max_x, _, _ = get_current_bounds()
        state["cx"] -= (max_x - min_x) * 0.2
        render()
        page.update()

    def pan_right(e):
        min_x, max_x, _, _ = get_current_bounds()
        state["cx"] += (max_x - min_x) * 0.2
        render()
        page.update()

    def zoom_in(e):
        state["factor"] = min(12.0, state["factor"] * 1.4)
        render()
        page.update()

    def zoom_out(e):
        state["factor"] = max(0.5, state["factor"] / 1.4)
        render()
        page.update()

    def zoom_reset(e):
        state["factor"] = 1.0
        state["cx"] = (x1 + x2) / 2
        state["cy"] = (y1 + y2) / 2
        render()
        page.update()

    render()

    interactive_canvas = ft.GestureDetector(
        content=canvas_holder,
        on_pan_start=on_pan_start,
        on_pan_update=on_pan_update,
        on_pan_end=on_pan_end,
        drag_interval=30,
    )

    toolbar = ft.Row([
        ft.IconButton(ft.Icons.ARROW_BACK_IOS_NEW, icon_color=TEXT_MAIN, icon_size=15, on_click=pan_left, tooltip="Влево"),
        ft.IconButton(ft.Icons.ARROW_FORWARD_IOS, icon_color=TEXT_MAIN, icon_size=15, on_click=pan_right, tooltip="Вправо"),
        ft.IconButton(ft.Icons.ZOOM_OUT, icon_color=ACCENT_CYAN, icon_size=18, on_click=zoom_out, tooltip="Отдалить"),
        zoom_label,
        ft.IconButton(ft.Icons.ZOOM_IN, icon_color=ACCENT_CYAN, icon_size=18, on_click=zoom_in, tooltip="Приблизить"),
        ft.IconButton(ft.Icons.REFRESH, icon_color=TEXT_MUTED, icon_size=16, on_click=zoom_reset, tooltip="Сброс"),
    ], spacing=0, alignment=ft.MainAxisAlignment.END)

    return ft.Container(
        content=ft.Column([
            ft.Column([
                ft.Text(title, size=14, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
                ft.Text(subtitle, size=11, color=TEXT_MUTED) if subtitle else ft.Container(),
            ], spacing=1),
            toolbar,
            interactive_canvas,
        ], spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        alignment=ft.Alignment.CENTER,
        border=ft.Border.all(1, BORDER_COLOR),
        border_radius=12,
        padding=8,
        bgcolor=BG_CARD,
    )

def styled_input(label, value, expand=False):
    return ft.TextField(
        label=label,
        value=value,
        dense=True,
        expand=expand,
        bgcolor=BG_INPUT,
        border_color=BORDER_COLOR,
        focused_border_color=ACCENT_CYAN,
        color=TEXT_MAIN,
        label_style=ft.TextStyle(color=TEXT_MUTED, size=12),
    )

def main(page: ft.Page):
    page.title = "Справочник численных методов"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG_PAGE
    page.scroll = ft.ScrollMode.AUTO

    # --- 1. ПОГРЕШНОСТИ ---
    e_tochn = styled_input("Точное значение", "3.1415")
    e_pribl = styled_input("Приближенное значение", "3.14")
    e_x = styled_input("Число X", "12.0", expand=True)
    e_ex = styled_input("Погр. ΔX", "0.1", expand=True)
    e_y = styled_input("Число Y", "4.0", expand=True)
    e_ey = styled_input("Погр. ΔY", "0.1", expand=True)
    out_err = ft.Text(size=13, color=TEXT_MAIN, selectable=True)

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
        ft.Text("1. Теория погрешностей", size=20, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        ft.Text("Δ = |x - x*|,  δ = (Δ / |x|) · 100%", italic=True, color=ACCENT_CYAN, size=13),
        e_tochn, e_pribl,
        ft.Row([e_x, e_ex]),
        ft.Row([e_y, e_ey]),
        ft.Button("Рассчитать", on_click=run_err, icon=ft.Icons.CALCULATE, bgcolor=ACCENT_CYAN, color="#0B0F19"),
        ft.Container(out_err, padding=12, bgcolor=BG_CARD, border=ft.Border.all(1, BORDER_COLOR), border_radius=12)
    ], spacing=10)

    # --- 2. ПРОИЗВОДНАЯ ---
    d_expr = styled_input("Функция f(x)", "x**2 + 3*x")
    d_x = styled_input("Точка x0", "2.0", expand=True)
    d_a = styled_input("От a", "-4", expand=True)
    d_b = styled_input("До b", "4", expand=True)
    out_diff = ft.Text(size=14, weight=ft.FontWeight.BOLD, color=ACCENT_GREEN, selectable=True)
    chart_diff_box = ft.Container()

    def run_diff(e):
        try:
            expr = d_expr.value
            x0, a, b = float(d_x.value), float(d_a.value), float(d_b.value)
            fx, dfx = eval_f(expr, x0), eval_df(expr, x0)
            out_diff.value = f"f({x0}) = {fx:.4f}   |   f'({x0}) = {dfx:.4f}"

            sample_y = [eval_f(expr, a + i * (b - a) / 40) for i in range(41)] + [eval_df(expr, a + i * (b - a) / 40) for i in range(41)]
            bounds = (a, b, min(sample_y) - 1, max(sample_y) + 1)

            def build_diff(min_x, max_x, min_y, max_y):
                pts_f = [(min_x + i * (max_x - min_x) / 80, eval_f(expr, min_x + i * (max_x - min_x) / 80)) for i in range(81)]
                pts_df = [(min_x + i * (max_x - min_x) / 80, eval_df(expr, min_x + i * (max_x - min_x) / 80)) for i in range(81)]
                return (
                    [(pts_f, ACCENT_CYAN, False, 2.5), (pts_df, ACCENT_RED, False, 2.2)],
                    [(x0, fx, ACCENT_CYAN, f"f={fx:.1f}", -16), (x0, dfx, ACCENT_RED, f"f'={dfx:.1f}", 6)]
                )

            chart_diff_box.content = make_zoomable_plot(
                page, "График функции и производной", build_diff, bounds,
                subtitle="Двигай пальцем по графику или стрелками ◀ ▶"
            )
        except Exception as ex:
            out_diff.value = f"Ошибка: {ex}"
        page.update()

    view_diff = ft.Column([
        ft.Text("2. Производная и график", size=20, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        d_expr,
        ft.Row([d_x, d_a, d_b]),
        ft.Button("Вычислить и построить", on_click=run_diff, icon=ft.Icons.SHOW_CHART, bgcolor=ACCENT_CYAN, color="#0B0F19"),
        out_diff,
        chart_diff_box
    ], spacing=10)

    # --- 3. КОРНИ УРАВНЕНИЙ ---
    r_expr = styled_input("Уравнение f(x) = 0", "x**3 - 6*x**2 + 11*x - 6")
    r_a = styled_input("a", "0", expand=True)
    r_b = styled_input("b", "4", expand=True)
    r_step = styled_input("Шаг", "0.3", expand=True)
    out_roots = ft.Text(size=12, font_family="monospace", color=TEXT_MAIN, selectable=True)
    root_selector_row = ft.Row(wrap=True, spacing=6)
    charts_roots_col = ft.Column(spacing=12)
    selected_root_idx = {"idx": 0}

    def render_root_plots(expr, a, b, root_blocks):
        if not root_blocks:
            charts_roots_col.controls = []
            return

        idx = min(selected_root_idx["idx"], len(root_blocks) - 1)
        rb = root_blocks[idx]
        x1_loc, x2_loc = rb["interval"]
        r_val = rb["root"]
        tan_steps = rb["tan_steps"]
        chord_steps = rb["chord_steps"]

        pad_loc = max(0.35, (x2_loc - x1_loc) * 0.9)
        lx1, lx2 = x1_loc - pad_loc, x2_loc + pad_loc
        loc_ys = [eval_f(expr, lx1 + i * (lx2 - lx1) / 40) for i in range(41)]
        loc_bounds = (lx1, lx2, min(loc_ys) - 0.2, max(loc_ys) + 0.2)

        def build_newton(min_x, max_x, min_y, max_y):
            pts_f = [(min_x + i * (max_x - min_x) / 90, eval_f(expr, min_x + i * (max_x - min_x) / 90)) for i in range(91)]
            series = [(pts_f, ACCENT_CYAN, False, 2.8)]
            markers = [(r_val, 0.0, ACCENT_GREEN, f"Корень x≈{r_val}", -16)]

            for xn, fx, x_next, it in tan_steps:
                series.append(([(xn, 0), (xn, fx)], TEXT_MUTED, False, 1.1))
                series.append(([(xn, fx), (x_next, 0)], ACCENT_ORANGE, False, 2.2))
                markers.append((xn, fx, ACCENT_ORANGE, "", 0))
                if it == 1:
                    markers.append((xn, 0, TEXT_MAIN, "x0", 6))
                elif it == 2:
                    markers.append((xn, 0, TEXT_MAIN, "x1", 6))
                elif it == 3:
                    markers.append((xn, 0, TEXT_MAIN, "x2", 6))
            return series, markers

        plot_tan = make_zoomable_plot(
            page,
            f"1. Метод касательных (Корень #{idx+1}: x≈{r_val})",
            build_newton,
            loc_bounds,
            subtitle="Двигай пальцем по графику • Оранжевый — касательные"
        )

        def build_chord(min_x, max_x, min_y, max_y):
            pts_f = [(min_x + i * (max_x - min_x) / 90, eval_f(expr, min_x + i * (max_x - min_x) / 90)) for i in range(91)]
            series = [(pts_f, ACCENT_CYAN, False, 2.8)]
            markers = [(r_val, 0.0, ACCENT_GREEN, f"x≈{r_val}", -16)]

            for l, fl, r, fr, c, it in chord_steps:
                series.append(([(l, fl), (r, fr)], ACCENT_RED, False, 2.2))
                series.append(([(l, 0), (l, fl)], TEXT_MUTED, False, 1.0))
                series.append(([(r, 0), (r, fr)], TEXT_MUTED, False, 1.0))
                if it <= 2:
                    markers.append((c, 0, ACCENT_PURPLE, f"x{it}", 6))
            return series, markers

        plot_chord = make_zoomable_plot(
            page,
            f"2. Метод хорд (Отрезок [{x1_loc}; {x2_loc}])",
            build_chord,
            loc_bounds,
            subtitle="Двигай пальцем по графику • Красный — хорды"
        )

        full_ys = [eval_f(expr, a + i * (b - a) / 60) for i in range(61)]
        full_bounds = (a, b, min(full_ys) - 1, max(full_ys) + 1)
        all_roots = [b_item["root"] for b_item in root_blocks]

        def build_full(min_x, max_x, min_y, max_y):
            pts_f = [(min_x + i * (max_x - min_x) / 100, eval_f(expr, min_x + i * (max_x - min_x) / 100)) for i in range(101)]
            markers = [(rv, 0.0, ACCENT_GREEN, f"x={rv}", -16) for rv in all_roots]
            return [(pts_f, ACCENT_CYAN, False, 2.5)], markers

        plot_full = make_zoomable_plot(
            page,
            f"3. Общий график на [{a}; {b}] и все корни",
            build_full,
            full_bounds,
            subtitle="Двигай пальцем по графику • Зелёные точки — корни"
        )

        charts_roots_col.controls = [plot_tan, plot_chord, plot_full]

    def run_roots(e):
        try:
            expr = r_expr.value
            a, b, step = float(r_a.value), float(r_b.value), float(r_step.value)
            summary, root_blocks = solve_all_roots_detailed(expr, a, b, step)
            out_roots.value = summary
            selected_root_idx["idx"] = 0

            def make_select_handler(i_root):
                def handler(ev):
                    selected_root_idx["idx"] = i_root
                    render_root_plots(expr, a, b, root_blocks)
                    page.update()
                return handler

            root_selector_row.controls = [
                ft.Button(
                    f"Корень {i+1} (x≈{rb['root']})",
                    on_click=make_select_handler(i),
                    bgcolor=BG_INPUT,
                    color=ACCENT_GREEN
                )
                for i, rb in enumerate(root_blocks)
            ] if len(root_blocks) > 1 else []

            render_root_plots(expr, a, b, root_blocks)
        except Exception as ex:
            out_roots.value = f"Ошибка: {ex}"
            charts_roots_col.controls = []
            root_selector_row.controls = []
        page.update()

    view_roots = ft.Column([
        ft.Text("3. Корни уравнений", size=20, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        ft.Text("Зум (🔍+) и перетаскивание пальцем по графику", italic=True, color=ACCENT_CYAN, size=12),
        r_expr,
        ft.Row([r_a, r_b, r_step]),
        ft.Button("Найти корни и построить", on_click=run_roots, icon=ft.Icons.SEARCH, bgcolor=ACCENT_CYAN, color="#0B0F19"),
        root_selector_row,
        charts_roots_col,
        ft.Text("Пошаговое решение:", size=15, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        ft.Container(out_roots, padding=12, bgcolor=BG_CARD, border=ft.Border.all(1, BORDER_COLOR), border_radius=12)
    ], spacing=10)

    # --- 4. ИНТЕРПОЛЯЦИЯ И ЭКСТРАПОЛЯЦИЯ ---
    i_xs = styled_input("Узлы X (через запятую)", "1, 2, 3, 4, 5")
    i_ys = styled_input("Значения Y (через запятую)", "2.1, 4.3, 8.9, 16.2, 31.5")
    i_xi = styled_input("x (интерп.)", "2.5", expand=True)
    i_xe = styled_input("x (экстрап.)", "6.0", expand=True)
    out_interp = ft.Text(size=12, font_family="monospace", color=TEXT_MAIN, selectable=True)
    charts_interp_col = ft.Column(spacing=12)

    def run_interp(e):
        try:
            xs = [float(v) for v in i_xs.value.replace(";", ",").split(",") if v.strip()]
            ys = [float(v) for v in i_ys.value.replace(";", ",").split(",") if v.strip()]
            xi, xe = float(i_xi.value), float(i_xe.value)
            pairs = sorted(zip(xs, ys))
            xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]

            yi_lag, lag_steps = lagrange_detailed(xs, ys, xi)
            nc = newton_coeffs(xs, ys)
            yi_new = newton_eval(xs, nc, xi)
            sc = cubic_spline_coeffs(xs, ys)
            yi_spl = spline_eval(xs, sc, xi)

            lin_c = fit_poly(xs, ys, 1)
            pol_c = fit_poly(xs, ys, 2)
            exp_c = fit_exp(xs, ys)
            ye_lin = eval_poly(lin_c, xe)
            ye_pol = eval_poly(pol_c, xe)

            sa, sb, scc, sd = sc
            spline_eqs = [
                f"  S_{idx+1}(x) на [{xs[idx]}; {xs[idx+1]}]: "
                f"{sa[idx]:.2f} + ({sb[idx]:.2f})·Δx + ({scc[idx]:.2f})·Δx² + ({sd[idx]:.2f})·Δx³"
                for idx in range(len(sa))
            ]

            exp_txt = (
                f"y = {exp_c[0]:.4f} · e^({exp_c[1]:.4f}·x)  =>  y({xe}) = {exp_c[0] * math.exp(exp_c[1] * xe):.5f}"
                if exp_c else "недопустимо (есть Y <= 0)"
            )

            out_interp.value = (
                f"=== 1. РЕШЕНИЕ ИНТЕРПОЛЯЦИИ (x* = {xi}) ===\n\n"
                f"А) Полином Лагранжа:\n" + "\n".join(lag_steps) + f"\n  --> ИТОГ L({xi}) = {yi_lag:.5f}\n\n"
                f"Б) Полином Ньютона:\n"
                f"  Разделенные разности: {[round(c, 4) for c in nc]}\n"
                f"  --> ИТОГ N({xi}) = {yi_new:.5f}\n\n"
                f"В) Кубические сплайны:\n" + "\n".join(spline_eqs) + f"\n  --> ИТОГ S({xi}) = {yi_spl:.5f}\n\n"
                + "=" * 36 + "\n\n"
                f"=== 2. РЕШЕНИЕ ЭКСТРАПОЛЯЦИИ / ПРОГНОЗА (x* = {xe}) ===\n\n"
                f"А) Линейная регрессия (МНК):\n"
                f"  Уравнение: y = {lin_c[1]:.4f}·x + ({lin_c[0]:.4f})\n"
                f"  Подстановка x={xe}: y = {lin_c[1]:.4f}·{xe} + ({lin_c[0]:.4f}) = {ye_lin:.5f}\n\n"
                f"Б) Полиномиальный прогноз (2-й степени):\n"
                f"  Уравнение: y = {pol_c[2]:.4f}·x² + ({pol_c[1]:.4f})·x + ({pol_c[0]:.4f})\n"
                f"  Подстановка x={xe}: y = {ye_pol:.5f}\n\n"
                f"В) Экспоненциальный прогноз:\n"
                f"  {exp_txt}"
            )

            spl_bounds = (xs[0] - 0.3, xs[-1] + 0.3, min(0, min(ys)) - 1, max(ys) + 2)
            def build_spl(min_x, max_x, min_y, max_y):
                x_s0 = max(xs[0], min_x)
                x_s1 = min(xs[-1], max_x)
                pts_spl = [(x_s0 + k * (x_s1 - x_s0) / 70, spline_eval(xs, sc, x_s0 + k * (x_s1 - x_s0) / 70)) for k in range(71)] if x_s1 > x_s0 else []
                series = [(pts_spl, ACCENT_PURPLE, False, 2.8)]
                for ux, uy in zip(xs, ys):
                    series.append(([(ux, min(0, min(ys))), (ux, uy)], BORDER_COLOR, False, 1.1))
                markers = [(ux, uy, ACCENT_RED, "", 0) for ux, uy in zip(xs, ys)]
                markers.append((xi, yi_spl, ACCENT_GREEN, f"S={yi_spl:.2f}", -16))
                return series, markers

            plot_spl = make_zoomable_plot(
                page, "3. Кубический сплайн S₁(x), S₂(x)...", build_spl, spl_bounds,
                subtitle="Двигай пальцем по графику • Фиолетовый — сплайн"
            )

            ex_min, ex_max = min(xs[0], xe) - 0.2, max(xs[-1], xe) + 0.3
            y_samples = [eval_poly(pol_c, ex_min + k * (ex_max - ex_min) / 30) for k in range(31)] + ys
            prog_bounds = (ex_min, ex_max, min(y_samples) - 1, max(y_samples) + 2)

            def build_prog(min_x, max_x, min_y, max_y):
                pts_pol = [(min_x + k * (max_x - min_x) / 70, eval_poly(pol_c, min_x + k * (max_x - min_x) / 70)) for k in range(71)]
                pts_lin = [(min_x + k * (max_x - min_x) / 70, eval_poly(lin_c, min_x + k * (max_x - min_x) / 70)) for k in range(71)]
                series = [
                    (pts_pol, ACCENT_ORANGE, False, 2.6),
                    (pts_lin, ACCENT_CYAN, False, 1.6),
                    (list(zip(xs, ys)), "#60A5FA", False, 1.4),
                ]
                markers = [(ux, uy, ACCENT_CYAN, "", 0) for ux, uy in zip(xs, ys)]
                markers.append((xe, ye_pol, ACCENT_RED, f"Прогноз={ye_pol:.1f}", -16))
                return series, markers

            plot_prog = make_zoomable_plot(
                page, "4. Моделирование прогноза (тренд)", build_prog, prog_bounds,
                subtitle="Двигай пальцем по графику • Оранжевый — парабола МНК"
            )

            charts_interp_col.controls = [plot_spl, plot_prog]
        except Exception as ex:
            out_interp.value = f"Ошибка: {ex}"
            charts_interp_col.controls = []
        page.update()

    view_interp = ft.Column([
        ft.Text("4. Интерполяция и Экстраполяция", size=20, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        ft.Text("Зум (🔍+) и перетаскивание пальцем по графику", italic=True, color=ACCENT_CYAN, size=12),
        i_xs, i_ys,
        ft.Row([i_xi, i_xe]),
        ft.Button("Рассчитать и построить", on_click=run_interp, icon=ft.Icons.TIMELINE, bgcolor=ACCENT_CYAN, color="#0B0F19"),
        charts_interp_col,
        ft.Text("Подробное решение:", size=15, weight=ft.FontWeight.BOLD, color=TEXT_MAIN),
        ft.Container(out_interp, padding=12, bgcolor=BG_CARD, border=ft.Border.all(1, BORDER_COLOR), border_radius=12)
    ], spacing=10)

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
        bgcolor=BG_CARD,
        indicator_color=BG_INPUT,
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

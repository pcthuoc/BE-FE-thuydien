# Volt Bootstrap 5 — Bảng màu & Quy tắc CSS

> Tài liệu tham chiếu khi viết template mới, tránh dùng sai màu Bootstrap mặc định.

## Font

| Property | Value |
|----------|-------|
| Font family | `"Nunito Sans", sans-serif` |
| Body font-size | `1rem` |
| Heading font-weight | `600` |

---

## Màu nền & Văn bản chính

| Vai trò | Hex | CSS class / var |
|---------|-----|-----------------|
| **Body text** | `#4A5073` | — (mặc định) |
| **Body background** | `#f5f8fb` | `.bg-soft`, `--bs-gray-200` |
| **Heading** | `#4A5073` | kế thừa body |
| **Link** | `#262B40` | `a` |
| **Muted text** | `#58677d` | `.text-muted` |

---

## Thang xám (Gray Scale)

| Bậc | Hex | Tên biến | Dùng cho |
|-----|-----|----------|----------|
| 100 | `#f3f7fa` | `--bs-gray-100` | |
| 200 | `#f5f8fb` | `--bs-gray-200` / `--bs-soft` | Body bg |
| 300 | `#F0F3F6` | `--bs-gray-300` / `--bs-lighten` | Live-values bg, bảng striped |
| 400 | `#eaedf2` | `--bs-gray-400` / `--bs-light` | `.border-light`, table border |
| 500 | `#d1d7e0` | `--bs-gray-500` | `.form-control` border |
| 600 | `#93a5be` | `--bs-gray-600` | Input group text |
| 700 | `#66799e` | `--bs-gray-700` | `.form-control` text, `.text-gray-700` |
| 800 | `#506690` | `--bs-gray-800` | Placeholder, `.nav-link` |
| body | `#4A5073` | `--bs-gray` | Body text, `.text-gray` |

---

## Màu ngữ nghĩa (Semantic)

| Tên | Hex | `.bg-*` | `.text-*` | Ghi chú |
|-----|-----|---------|-----------|---------|
| **primary** | `#262B40` | ✅ | ✅ | Sidebar, navbar, `.btn-primary` — **xanh navy đậm** |
| **secondary** | `#F8BD7A` | ✅ | ✅ | Cam vàng ấm |
| **tertiary** | `#1B998B` | ✅ | ✅ | Xanh teal |
| **quaternary** / **info** | `#0948B3` | ✅ | ✅ | **Xanh dương sáng** — dùng cho accent, link nổi bật |
| **success** | `#05A677` | ✅ | ✅ | Xanh lá |
| **warning** | `#f5b759` | ✅ | ✅ | Vàng hổ phách |
| **danger** | `#FA5252` | ✅ | ✅ | Đỏ |
| **dark** | `#262B40` | ✅ | ✅ | Giống primary |
| **black** | `#2e3650` | ✅ | ✅ | Nhạt hơn dark một chút |
| **light** | `#eaedf2` | ✅ | ✅ | Giống gray-400 |
| **white** | `#ffffff` | ✅ | ✅ | |

---

## Form Controls

| Property | Value | Ghi chú |
|----------|-------|---------|
| Text color | `#66799e` | gray-700 |
| Background | `#ffffff` | |
| Border | `0.0625rem solid #d1d7e0` | gray-500, **không phải `1px`** |
| Border radius | `0.5rem` | |
| Placeholder | `#506690` | gray-800, opacity 1 |
| Focus border | `#566190` | |
| Focus shadow | `0 0 0 0.2rem rgba(38,43,64,0.25)` | navy tint |
| Disabled bg | `#f5f8fb` | |
| **form-control-sm** | font `0.875rem`, padding `0.25rem 0.5rem`, radius `0.1rem` | |

> **Lưu ý:** Volt dùng `0.0625rem` (= 1px) cho border, **không** dùng `1px solid #ced4da` kiểu Bootstrap gốc.

---

## Cards

| Property | Value |
|----------|-------|
| Background | `#ffffff` |
| Border | `0.0625rem solid rgba(46,54,80, 0.125)` |
| Border radius | `0.5rem` |
| `.card-header` bg | `rgba(46,54,80, 0.03)` — gần như trong suốt |
| `.card-header` border-bottom | `0.0625rem solid rgba(46,54,80, 0.125)` |
| `.card-body` padding | `1.25rem 1.5rem` |

### Classes thường dùng trong project

```html
<!-- Card tiêu chuẩn -->
<div class="card bg-white border-light shadow-sm mb-4">

<!-- Card với header -->
<div class="card bg-white border-light shadow-sm mb-4">
    <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Tiêu đề</h5>
        <button class="btn btn-primary btn-sm">Hành động</button>
    </div>
    <div class="card-body">...</div>
</div>

<!-- Card gọn (card-body trực tiếp) -->
<div class="card card-body bg-white border-light shadow-sm mb-4">
```

---

## Buttons

| Class | Background | Text | Border |
|-------|------------|------|--------|
| `.btn-primary` | `#262B40` | `#fff` | `#262B40` |
| `.btn-secondary` | `#F8BD7A` | `#262B40` | `#F8BD7A` |
| `.btn-tertiary` | `#1B998B` | `#fff` | `#1B998B` |
| `.btn-info` | `#0948B3` | `#fff` | `#0948B3` |
| `.btn-success` | `#05A677` | `#fff` | `#05A677` |
| `.btn-warning` | `#f5b759` | `#262B40` | `#f5b759` |
| `.btn-danger` | `#FA5252` | `#fff` | `#FA5252` |

---

## Badges

Badge text mặc định `#fff`. Màu nền theo `.bg-*`:

```html
<span class="badge bg-success">Online</span>      <!-- #05A677 -->
<span class="badge bg-danger">Offline</span>       <!-- #FA5252 -->
<span class="badge bg-warning">Bảo trì</span>      <!-- #f5b759, text dark -->
<span class="badge bg-primary">Mặc định</span>     <!-- #262B40 -->
<span class="badge bg-info">Thông tin</span>        <!-- #0948B3 -->
```

---

## Tables

| Property | Value |
|----------|-------|
| Text | `#4A5073` |
| Border | `#eaedf2` (gray-400) |
| Striped bg | `rgba(46,54,80, 0.05)` |
| Hover bg | `rgba(46,54,80, 0.075)` |
| `thead th` | font-size `0.75rem`, weight `700` |

---

## Sidebar & Navbar

| Element | Background | Text |
|---------|------------|------|
| `.sidebar` | `#262B40` | `#fff` |
| `.navbar-dark` | `#262B40` | `rgba(255,255,255,0.9)` |

---

## Gradient (dùng trong dashboard)

```css
/* Mặc định */  linear-gradient(135deg, #667eea, #764ba2)  /* tím-indigo */
/* Online */     linear-gradient(135deg, #10b981, #059669)  /* xanh lá */
/* Warning */    linear-gradient(135deg, #f59e0b, #d97706)  /* hổ phách */
/* Offline */    linear-gradient(135deg, #ef4444, #dc2626)  /* đỏ */
```

---

## Tổng quan màu sắc

```
Tông chủ đạo: XANH NAVY ĐẬM (#262B40) + xám xanh (blue-gray)
Accent: Xanh dương sáng (#0948B3) cho link/icon nổi bật
Nền: Trắng ngà (#f5f8fb) → Trắng (#fff) cho card
Text: Xám xanh đậm (#4A5073) → nhạt dần (#58677d → #66799e → #93a5be)
Border: Mỏng 0.0625rem, xám nhẹ (#d1d7e0 form, #eaedf2 table/card)
```

### ❌ KHÔNG dùng màu Bootstrap gốc

| Sai (Bootstrap) | Đúng (Volt) | Tại sao |
|-----------------|-------------|---------|
| `#0d6efd` | `#0948B3` hoặc `#262B40` | Primary của Volt là navy, accent blue là `#0948B3` |
| `#212529` | `#262B40` hoặc `#4A5073` | Body text / dark |
| `#6c757d` | `#58677d` | text-muted |
| `#495057` | `#4A5073` | Body text |
| `#ced4da` | `#d1d7e0` | Form border |
| `#dee2e6` | `#eaedf2` | Border-light |
| `#f8f9fa` | `#f5f8fb` | Soft bg |
| `1px solid` | `0.0625rem solid` | Volt dùng rem cho border |

---

## Classes hay dùng nhất (thống kê từ templates)

| Class | Số lần | Ghi chú |
|-------|--------|---------|
| `text-muted` | 159 | `#58677d` |
| `border-light` | 70 | `#eaedf2` |
| `text-danger` | 72 | `#FA5252` |
| `btn-primary` | 67 | Nền `#262B40` |
| `bg-white` | 62 | |
| `text-primary` | 55 | `#262B40` navy |
| `text-success` | 48 | `#05A677` |
| `shadow-sm` | — | Dùng mọi card |
| `table-sm table-borderless` | — | Cho info panel nhỏ gọn |

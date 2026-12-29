/* gdiplus.dll intermedia para Wine. Solo cambia las funciones del final de este archivo; el resto pasa a gdiplus_wine.dll,
 * que es una copia del GDI+ de Wine. No modifica nada de DIALux.
 *
 * Por qué: DIALux reserva la altura de cada texto del informe con GdipMeasureString. Wine usa la altura de
 * línea redondeada a píxeles y no corta en los guiones, así que reserva de menos y la última línea
 * desaparece del PDF. Windows devuelve  líneas * interlineado + 1/8 del tamaño de letra.
 * Además, Wine llama negrita a toda letra más gruesa que la normal, y el PDF engordaba los títulos (SemiBold).
 *
 * El diagrama polar se graba como metarchivo, en milímetros. Al reproducirlo, Wine pasa la letra de milímetros
 * a píxeles dos veces y sale 3,78 veces más grande. Si la letra se graba en unidades de página, lo hace una vez. */
#include <windows.h>

typedef struct { float X, Y, Width, Height; } RectF;
#define GP(f) __declspec(dllimport) int WINAPI f
GP(wine_MeasureString)(void *, const WCHAR *, int, void *, const RectF *, void *, RectF *, int *, int *);
GP(wine_GetFontHeight)(void *, void *, float *);
GP(wine_GetFamily)(void *, void **);
GP(wine_DeleteFontFamily)(void *);
GP(wine_GetFontStyle)(void *, int *);
GP(wine_GetFontSize)(void *, float *);
GP(wine_GetFontUnit)(void *, int *);
GP(wine_CreateFont)(void *, float, int, int, void **);
GP(wine_DeleteFont)(void *);
GP(wine_GetEmHeight)(void *, int, UINT16 *);
GP(wine_GetLineSpacing)(void *, int, UINT16 *);
GP(wine_GetStringFormatFlags)(void *, int *);
GP(wine_StringFormatGetGenericTypographic)(void **);
GP(wine_DrawString)(void *, const WCHAR *, int, void *, const RectF *, void *, void *);
GP(wine_GetImageGraphicsContext)(void *, void **);
GP(wine_GetImageType)(void *, int *);
GP(wine_DeleteGraphics)(void *);
GP(wine_GetPageUnit)(void *, int *);
GP(wine_GetPageScale)(void *, float *);
GP(wine_GetDpiY)(void *, float *);

#define VERTICAL 0x2
#define NOWRAP   0x1000
#define LINEAS_ENTERAS 0x2000
#define ESCALA 16 /* se mide en grande para que el redondeo a píxeles no cuente */

struct medida { void *g, *letra, *formato; float margen; };

static float ancho(const struct medida *m, const WCHAR *s, int n)
{
    RectF r = {0, 0, 0, 0}, b = {0, 0, 0, 0};
    while (n && s[n - 1] == ' ') n--;
    if (!n || wine_MeasureString(m->g, s, n, m->letra, &r, m->formato, &b, NULL, NULL)) return 0;
    return b.Width / ESCALA + m->margen;
}

static BOOL corte(const WCHAR *s, int i, int n) /* ¿se puede partir la línea antes de s[i]? */
{
    if (i >= n || s[i] == ' ') return i >= n;
    return s[i - 1] == ' ' || (s[i - 1] == '-' && i > 1 && s[i - 2] != ' ') || s[i] >= 0x2e80 || s[i - 1] >= 0x2e80;
}

static int fin_de_linea(const struct medida *m, const WCHAR *s, int n, float max)
{
    int i, cabe = 0, a, b;
    if (max <= 0 || ancho(m, s, n) <= max) return n;
    for (i = 1; i <= n; i++)
        if (corte(s, i, n)) { if (ancho(m, s, i) > max) break; cabe = i; }
    if (cabe) return cabe;
    for (a = 1, b = i > n ? n : i; a < b; ) /* una sola palabra más ancha que la columna */
    {
        int c = (a + b + 1) / 2;
        if (ancho(m, s, c) <= max) a = c; else b = c - 1;
    }
    return a;
}

int WINAPI GdipMeasureString(void *g, const WCHAR *s, int n, void *letra, const RectF *r, void *formato,
                             RectF *b, int *caben, int *lineas)
{
    struct medida m = {g, NULL, NULL, 0};
    void *familia = NULL;
    float alto = 0, em, tam = 0, mayor = 0, total;
    int c0 = 0, l0 = 0, st, estilo = 0, unidad = 0, flags = 0, i, nl = 0, max_l = 0x7fffffff, usado = 0;
    UINT16 uem = 0, uls = 0;
    RectF libre = {0, 0, 0, 0}, x, y;

    st = wine_MeasureString(g, s, n, letra, r, formato, b, &c0, &l0);
    if (caben) *caben = c0;
    if (lineas) *lineas = l0;
    if (st || !l0) return st;
    if (n < 0) n = lstrlenW(s);
    if (formato) wine_GetStringFormatFlags(formato, &flags);
    if (flags & VERTICAL) return st;
    for (i = 0; i < n; i++) if (s[i] == '\t' || s[i] == '&') return st;

    if (wine_GetFontHeight(letra, g, &alto) || alto <= 0 || wine_GetFamily(letra, &familia)) return st;
    wine_GetFontStyle(letra, &estilo); wine_GetFontSize(letra, &tam); wine_GetFontUnit(letra, &unidad);
    wine_GetEmHeight(familia, estilo, &uem); wine_GetLineSpacing(familia, estilo, &uls);
    if (!uem || !uls || wine_StringFormatGetGenericTypographic(&m.formato) ||
        wine_CreateFont(familia, tam * ESCALA, estilo, unidad, &m.letra)) goto fin;
    em = alto * uem / uls;

    /* El formato normal deja 1/6 de margen a cada lado y 1/8 debajo; el tipográfico, nada */
    if (!wine_MeasureString(g, L"x", 1, letra, &libre, formato, &x, NULL, NULL) &&
        !wine_MeasureString(g, L"x", 1, letra, &libre, m.formato, &y, NULL, NULL) && x.Width - y.Width > em / 6)
        m.margen = em / 3;

    if (r->Height > 0)
    {
        max_l = (int)(r->Height / alto + 0.001f);
        if (!(flags & LINEAS_ENTERAS) && max_l * alto < r->Height - 0.01f) max_l++;
    }
    for (i = 0; i < n && nl < max_l; nl++)
    {
        int p = i, f, largo;
        float w;
        while (p < n && s[p] != '\n') p++;
        largo = p - i;
        if (largo && s[p - 1] == '\r' && p < n) largo--;
        f = (flags & NOWRAP) ? largo : fin_de_linea(&m, s + i, largo, r->Width);
        w = ancho(&m, s + i, f);
        if (w > mayor) mayor = w;
        i += f;
        while (f < largo && i < p && s[i] == ' ') i++;
        if (f >= largo) i = p + 1;
        usado = i < n ? i : n;
    }
    if (!nl) goto fin;
    total = nl * alto + (m.margen ? em / 8 : 0);
    if (r->Height > 0 && total > r->Height) total = r->Height;
    if (r->Width > 0 && mayor > r->Width) mayor = r->Width;
    b->Width = mayor;
    b->Height = total;
    if (caben) *caben = usado;
    if (lineas) *lineas = nl;
fin:
    if (m.letra) wine_DeleteFont(m.letra);
    if (familia) wine_DeleteFontFamily(familia);
    return st;
}

int WINAPI GdipGetFontStyle(void *letra, int *estilo)
{
    void *familia = NULL, *normal = NULL;
    int e = 0, st = wine_GetFontStyle(letra, estilo);
    if (st || !(*estilo & 1) || wine_GetFamily(letra, &familia)) return st;
    if (!wine_CreateFont(familia, 10, 0, 3, &normal))
    {
        if (!wine_GetFontStyle(normal, &e) && (e & 1)) *estilo &= ~1; /* gruesa de por sí: no es negrita */
        wine_DeleteFont(normal);
    }
    wine_DeleteFontFamily(familia);
    return st;
}

/* Lienzos abiertos que graban un metarchivo. Si no cupieran, se dibuja como siempre. */
static void *volatile grabando[256];

static BOOL cambia(void *de, void *a)
{
    int i;
    for (i = 0; i < 256; i++) if (InterlockedCompareExchangePointer(&grabando[i], a, de) == de) return TRUE;
    return FALSE;
}

static BOOL graba(void *g)
{
    int i;
    for (i = 0; i < 256; i++) if (grabando[i] == g) return TRUE;
    return FALSE;
}

int WINAPI GdipGetImageGraphicsContext(void *imagen, void **g)
{
    int tipo = 0, st = wine_GetImageGraphicsContext(imagen, g);
    if (!st && !wine_GetImageType(imagen, &tipo) && tipo == 2) cambia(NULL, *g);
    return st;
}

int WINAPI GdipDeleteGraphics(void *g)
{
    if (g) cambia(g, NULL);
    return wine_DeleteGraphics(g);
}

static float pulgadas(int unidad) /* punto, pulgada, documento y milímetro; 0 si no es una medida física */
{
    return unidad == 3 ? 1 / 72.0f : unidad == 4 ? 1 : unidad == 5 ? 1 / 300.0f : unidad == 6 ? 1 / 25.4f : 0;
}

int WINAPI GdipDrawString(void *g, const WCHAR *s, int n, void *letra, const RectF *r, void *formato, void *pincel)
{
    void *familia = NULL, *nueva = NULL;
    int pagina = 0, unidad = 0, estilo = 0, st;
    float tam = 0, escala = 1, ppp = 96;
    RectF x;

    if (!g || !letra || !r || !graba(g) || wine_GetPageUnit(g, &pagina) || !pulgadas(pagina) ||
        wine_GetFontUnit(letra, &unidad) || !pulgadas(unidad) || wine_GetPageScale(g, &escala) || escala <= 0 ||
        wine_GetFontSize(letra, &tam) || wine_GetFontStyle(letra, &estilo) || wine_GetFamily(letra, &familia))
        return wine_DrawString(g, s, n, letra, r, formato, pincel);

    tam *= pulgadas(unidad) / pulgadas(pagina) / escala;
    if (wine_CreateFont(familia, tam, estilo, 2, &nueva)) st = wine_DrawString(g, s, n, letra, r, formato, pincel);
    else
    {
        x = *r;
        /* Con la letra en píxeles, Wine encoge el margen izquierdo (1/6 de letra): se repone */
        if (!formato && !x.Width && !wine_GetDpiY(g, &ppp)) x.X += tam / 6 * (1 - 1 / (ppp * pulgadas(pagina)));
        st = wine_DrawString(g, s, n, nueva, &x, formato, pincel);
        wine_DeleteFont(nueva);
    }
    wine_DeleteFontFamily(familia);
    return st;
}

BOOL WINAPI DllMain(HINSTANCE h, DWORD motivo, void *x) { return TRUE; }

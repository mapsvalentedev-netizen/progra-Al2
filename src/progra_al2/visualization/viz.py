from pathlib import Path

from adjustText import adjust_text
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from typing import Callable


def graficar_dispersion_entidades(
    df_principal: pd.DataFrame,
    df_destacados: pd.DataFrame,
    ruta_salida: str | Path,
    *,
    col_entidad: str = "col_entidad",
    col_x: str = "col_x",
    col_y: str = "col_y",
    etiqueta_grupo_1: str = "Grupo principal",
    etiqueta_grupo_2: str = "Resto de entidades",
    etiqueta_mediana: str = "Mediana",
    etiqueta_x: str = "Eje X",
    etiqueta_y: str = "Eje Y",
    titulo: str = "Título del gráfico",
    subtitulo: str = "Subtítulo o nota metodológica",
    top_n_y: int = 3,
    color_grupo_1: str = "#2b6cb0",
    color_grupo_2: str = "#cbd5e0",
    color_mediana: str = "#a0aec0",
    color_texto_mediana: str = "#718096",
    color_subtitulo: str = "#4a5568",
    tamano_grupo_1: float = 110,
    tamano_grupo_2: float = 45,
    figsize: tuple[float, float] = (11, 7),
    dpi: int = 160,
    mostrar: bool = True,
) -> tuple[plt.Figure, plt.Axes]:
    """Genera y guarda el gráfico de dispersión separando etiquetas automáticamente con adjustText."""
    df_plot = df_principal.copy()
    df_plot["_grupo"] = (
        df_plot[col_entidad]
        .isin(df_destacados[col_entidad])
        .map({True: etiqueta_grupo_1, False: etiqueta_grupo_2})
    )
    mediana_y = df_plot[col_y].median()

    fig, ax = plt.subplots(figsize=figsize)
    sns.scatterplot(
        data=df_plot.sort_values("_grupo", ascending=False),
        x=col_x,
        y=col_y,
        hue="_grupo",
        hue_order=[etiqueta_grupo_1, etiqueta_grupo_2],
        palette={etiqueta_grupo_1: color_grupo_1, etiqueta_grupo_2: color_grupo_2},
        size="_grupo",
        sizes={etiqueta_grupo_1: tamano_grupo_1, etiqueta_grupo_2: tamano_grupo_2},
        edgecolor="white",
        ax=ax,
    )
    ax.axhline(mediana_y, ls="--", lw=1, color=color_mediana, zorder=0)
    ax.text(
        df_plot[col_x].max(),
        mediana_y + 0.3,
        f"{etiqueta_mediana}: {mediana_y:.0f} {etiqueta_y.lower()}",
        ha="right",
        fontsize=8,
        color=color_texto_mediana,
    )

    # Identificación automática: entidades destacadas + top N en el eje Y
    entidades_a_etiquetar = set(df_destacados[col_entidad]) | set(
        df_plot.nlargest(top_n_y, col_y)[col_entidad]
    )
    df_etiquetas = df_plot[df_plot[col_entidad].isin(entidades_a_etiquetar)]

    textos = [
        ax.text(
            getattr(row, col_x),
            getattr(row, col_y),
            f"{getattr(row, col_entidad)} ({getattr(row, col_y):.0f})",
            fontsize=8,
            color="#1a202c",
        )
        for row in df_etiquetas.itertuples()
    ]

    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    ax.set_ylim(0, df_plot[col_y].max() + 2)
    ax.legend(title=None, loc="upper right", frameon=True)
    ax.set_title(titulo, loc="left", fontsize=13, pad=24)
    ax.text(
        0,
        1.015,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9,
        color=color_subtitulo,
        va="bottom",
    )
    sns.despine()
    plt.tight_layout()

    # Empuja las etiquetas para evitar encimarse entre sí y con los puntos
    adjust_text(
        textos,
        x=df_plot[col_x].to_numpy(),
        y=df_plot[col_y].to_numpy(),
        ax=ax,
        arrowprops=dict(arrowstyle="-", color=color_mediana, lw=0.6),
    )

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")

    if mostrar:
        plt.show()

    return fig, ax



def graficar_barras_ranking_categorias(
    df_datos: pd.DataFrame,
    ruta_salida: str | Path,
    *,
    col_etiqueta_principal: str = "col_etiqueta_1",
    col_etiqueta_secundaria: str | None = "col_etiqueta_2",
    separador_etiqueta: str = " — ",
    col_valor: str = "col_valor",
    col_condicion: str = "col_condicion",
    umbral_condicion: float | int = 1,
    etiqueta_condicion_true: str = "Condición cumplida",
    etiqueta_condicion_false: str = "Condición no cumplida",
    col_anio: str = "col_anio",
    col_pico: str = "col_pico",
    plantilla_anotacion: Callable[[object], str] | None = None,
    offset_x_texto: float = 1.5,
    factor_xlim: float = 1.42,
    etiqueta_x: str = "Eje X",
    etiqueta_y: str = "Eje Y",
    titulo: str = "Título del gráfico",
    subtitulo: str = "Subtítulo o nota metodológica",
    color_true: str = "#1a365d",
    color_false: str = "#63b3ed",
    color_subtitulo: str = "#4a5568",
    loc_leyenda: str = "lower right",
    figsize: tuple[float, float] = (11, 6),
    dpi: int = 160,
    mostrar: bool = True,
) -> tuple[plt.Figure, plt.Axes]:
    """Genera y guarda un gráfico de barras horizontales con anotaciones por fila."""
    df_plot = df_datos.copy()

    if col_etiqueta_secundaria:
        df_plot["_etiqueta_barra"] = (
            df_plot[col_etiqueta_principal].astype(str)
            + separador_etiqueta
            + df_plot[col_etiqueta_secundaria].astype(str)
        )
    else:
        df_plot["_etiqueta_barra"] = df_plot[col_etiqueta_principal].astype(str)

    df_plot["_categoria_condicion"] = df_plot[col_condicion].map(
        lambda val: etiqueta_condicion_true
        if val == umbral_condicion
        else etiqueta_condicion_false
    )

    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        data=df_plot,
        y="_etiqueta_barra",
        x=col_valor,
        hue="_categoria_condicion",
        hue_order=[etiqueta_condicion_true, etiqueta_condicion_false],
        palette={
            etiqueta_condicion_true: color_true,
            etiqueta_condicion_false: color_false,
        },
        dodge=False,
        ax=ax,
    )

    for i, row in enumerate(df_plot.itertuples()):
        val_x = getattr(row, col_valor)
        if plantilla_anotacion is not None:
            texto_anotacion = plantilla_anotacion(row)
        else:
            anio = getattr(row, col_anio)
            pico = getattr(row, col_pico)
            texto_anotacion = (
                f"{int(val_x)} sem. (debut {int(anio)}, pico #{int(pico)})"
            )

        ax.text(
            val_x + offset_x_texto,
            i,
            texto_anotacion,
            va="center",
            fontsize=8.5,
        )

    ax.set_xlim(0, df_plot[col_valor].max() * factor_xlim)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    ax.legend(title=None, loc=loc_leyenda, frameon=True)
    ax.set_title(titulo, loc="left", fontsize=13, pad=24)
    ax.text(
        0,
        1.015,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9,
        color=color_subtitulo,
        va="bottom",
    )
    sns.despine(left=True, bottom=True)
    plt.tight_layout()

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")

    if mostrar:
        plt.show()

    return fig, ax


def graficar_barras_tasa_exito(
    df_datos: pd.DataFrame,
    ruta_salida: str | Path,
    *,
    col_categoria: str = "col_categoria",
    col_exitos: str = "col_exitos",
    col_total: str = "col_total",
    col_tasa_pct: str = "col_tasa_pct",
    etiqueta_exitos: str = "#1",
    etiqueta_total: str = "total",
    plantilla_anotacion: Callable[[object], str] | None = None,
    offset_x_texto: float = 0.3,
    factor_xlim: float = 1.48,
    etiqueta_x: str = "Eje X",
    etiqueta_y: str = "Eje Y",
    titulo: str = "Título del gráfico",
    subtitulo: str = "Subtítulo o nota metodológica",
    color_barra: str = "#2f855a",
    color_subtitulo: str = "#4a5568",
    figsize: tuple[float, float] = (10, 5.5),
    dpi: int = 160,
    mostrar: bool = True,
) -> tuple[plt.Figure, plt.Axes]:
    """Genera y guarda un gráfico de barras horizontales con conteo y porcentaje por fila."""
    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        data=df_datos,
        y=col_categoria,
        x=col_exitos,
        color=color_barra,
        ax=ax,
    )

    for i, row in enumerate(df_datos.itertuples()):
        val_exitos = getattr(row, col_exitos)
        if plantilla_anotacion is not None:
            texto_anotacion = plantilla_anotacion(row)
        else:
            val_total = getattr(row, col_total)
            val_tasa = getattr(row, col_tasa_pct)
            texto_anotacion = (
                f"{int(val_exitos)} {etiqueta_exitos} de {int(val_total)} "
                f"({val_tasa:.1f}%)"
            )

        ax.text(
            val_exitos + offset_x_texto,
            i,
            texto_anotacion,
            va="center",
            fontsize=9,
        )

    ax.set_xlim(0, df_datos[col_exitos].max() * factor_xlim)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    ax.set_title(titulo, loc="left", fontsize=13, pad=24)
    ax.text(
        0,
        1.015,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9,
        color=color_subtitulo,
        va="bottom",
    )
    sns.despine(left=True, bottom=True)
    plt.tight_layout()

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")

    if mostrar:
        plt.show()

    return fig, ax

def graficar_dispersion_proporciones_grupos(
    df_base: pd.DataFrame,
    df_destacados: pd.DataFrame,
    ruta_salida: str | Path,
    *,
    col_entidad: str = "col_entidad",
    col_x: str = "col_x",
    col_y: str = "col_y",
    col_anio_grupo: str = "col_anio_grupo",
    separador_titulo_entidad: str = "/",
    separador_agrupados: str = " / ",
    sufijo_grupo_temporal: str = "s",
    paleta_grupos: list[str] | None = None,
    separacion_x_coincidentes: float = 0.9,
    margen_x_max: float = 5.0,
    margen_y_max: float = 6.0,
    proporciones: tuple[float, ...] = (0.25, 0.5),
    etiqueta_proporcion_plantilla: str = "{pct}% del tiempo en el #1",
    etiqueta_base: str = "Resto de canciones #1",
    titulo_leyenda_grupos: str = "Década del 1er #1",
    loc_leyenda: str = "upper left",
    etiqueta_x: str = "Semanas totales en el Hot 100",
    etiqueta_y: str = "Semanas en el #1",
    titulo: str = "Título del gráfico",
    subtitulo: str = "Subtítulo o nota metodológica",
    color_base: str = "#cbd5e0",
    color_linea_prop: str = "#a0aec0",
    color_texto_prop: str = "#718096",
    color_subtitulo: str = "#4a5568",
    tamano_base: float = 18,
    tamano_destacado: float = 90,
    usar_adjust_text: bool = True,
    figsize: tuple[float, float] = (12, 7.5),
    dpi: int = 160,
    mostrar: bool = True,
) -> tuple[plt.Figure, plt.Axes]:
    """Genera y guarda un gráfico de dispersión con líneas de proporción y etiquetas agrupadas."""
    df_top = df_destacados.copy()
    df_top["_grupo_periodo"] = (
        (df_top[col_anio_grupo] // 10 * 10).astype(int).astype(str)
        + sufijo_grupo_temporal
    )
    grupos_ordenados = sorted(df_top["_grupo_periodo"].unique())

    colores_default = [
        "#dd6b20",
        "#38a169",
        "#3182ce",
        "#6b46c1",
        "#d53f8c",
        "#718096",
    ]
    base_paleta = paleta_grupos if paleta_grupos else colores_default
    paleta_mapeada = dict(
        zip(
            grupos_ordenados,
            [base_paleta[i % len(base_paleta)] for i in range(len(grupos_ordenados))],
        )
    )

    # Separa ligeramente los puntos que coinciden en (x, y) para que se distingan los colores
    conteo_grupo = df_top.groupby([col_x, col_y])[col_entidad].transform("count")
    orden_en_punto = df_top.groupby([col_x, col_y]).cumcount()
    df_top["_x_plot"] = (
        df_top[col_x]
        + (orden_en_punto - (conteo_grupo - 1) / 2.0) * separacion_x_coincidentes
    )

    fig, ax = plt.subplots(figsize=figsize)
    sns.scatterplot(
        data=df_base,
        x=col_x,
        y=col_y,
        color=color_base,
        s=tamano_base,
        alpha=0.6,
        linewidth=0,
        label=etiqueta_base,
        ax=ax,
    )
    sns.scatterplot(
        data=df_top,
        x="_x_plot",
        y=col_y,
        hue="_grupo_periodo",
        hue_order=grupos_ordenados,
        palette=paleta_mapeada,
        s=tamano_destacado,
        edgecolor="white",
        ax=ax,
    )

    x_max = df_base[col_x].max() + margen_x_max
    y_max = df_top[col_y].max() + margen_y_max

    for prop in proporciones:
        ax.plot(
            [0, x_max],
            [0, x_max * prop],
            ls="--",
            lw=1,
            color=color_linea_prop,
            zorder=0,
        )
        x_txt = min(x_max * 0.97, (y_max * 0.93) / prop)
        ax.text(
            x_txt,
            x_txt * prop + 0.6,
            etiqueta_proporcion_plantilla.format(pct=int(prop * 100)),
            ha="right",
            fontsize=8,
            color=color_texto_prop,
        )

    textos_anotados = []
    for (x_val, y_val), grupo in df_top.groupby([col_x, col_y]):
        nombres_cortos = grupo[col_entidad].astype(str).str.split(separador_titulo_entidad).str[0]
        texto_etiqueta = separador_agrupados.join(nombres_cortos)
        txt = ax.text(
            x_val,
            y_val,
            texto_etiqueta,
            fontsize=8,
            color="#1a202c",
            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85),
        )
        textos_anotados.append(txt)

    ax.set_xlim(0, x_max)
    ax.set_ylim(0, y_max)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    ax.set_title(titulo, loc="left", fontsize=13, pad=24)
    ax.text(
        0,
        1.015,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9,
        color=color_subtitulo,
        va="bottom",
    )
    ax.legend(title=titulo_leyenda_grupos, loc=loc_leyenda, frameon=True)
    sns.despine()
    plt.tight_layout()

    if usar_adjust_text and textos_anotados:
        try:
            adjust_text(
                textos_anotados,
                x=df_top["_x_plot"].to_numpy(),
                y=df_top[col_y].to_numpy(),
                ax=ax,
                expand=(1.4, 1.8),
                arrowprops=dict(arrowstyle="-", color=color_texto_prop, lw=0.6),
            )
        except TypeError:
            adjust_text(
                textos_anotados,
                x=df_top["_x_plot"].to_numpy(),
                y=df_top[col_y].to_numpy(),
                ax=ax,
                expand_points=(1.4, 1.8),
                expand_text=(1.3, 1.6),
                arrowprops=dict(arrowstyle="-", color=color_texto_prop, lw=0.6),
            )

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")

    if mostrar:
        plt.show()

    return fig, ax

def graficar_barras_serie_anual_estado(
    df_anual: pd.DataFrame,
    ruta_salida: str | Path,
    *,
    anio_inicio: int = 1958,
    anio_fin: int = 2026,
    col_periodo: str = "col_periodo",
    col_cantidad: str = "col_cantidad",
    col_rango: str = "col_rango",
    umbral_destacado: int | float = 1,
    etiqueta_destacado: str = "Estado destacado",
    etiqueta_secundario: str = "Estado secundario",
    etiqueta_sin_dato: str = "Sin presencia",
    prefijo_anotacion: str = "#",
    offset_y_texto: float = 0.15,
    margen_ylim: float = 1.5,
    rotacion_x: float = 90,
    etiqueta_x: str = "Eje X",
    etiqueta_y: str = "Eje Y",
    titulo: str = "Título del gráfico",
    subtitulo: str = "Subtítulo o nota metodológica",
    color_destacado: str = "#c53030",
    color_secundario: str = "#feb2b2",
    color_sin_dato: str = "#e2e8f0",
    color_subtitulo: str = "#4a5568",
    loc_leyenda: str = "upper left",
    figsize: tuple[float, float] = (12, 5),
    dpi: int = 160,
    mostrar: bool = True,
) -> tuple[plt.Figure, plt.Axes]:
    """Genera y guarda un gráfico de barras por período continuo con tres estados."""
    df_plot = (
        df_anual.set_index(col_periodo)
        .reindex(range(anio_inicio, anio_fin + 1))
        .rename_axis(col_periodo)
        .reset_index()
    )
    df_plot[col_cantidad] = df_plot[col_cantidad].fillna(0)

    def _clasificar_estado(val: object) -> str:
        if val == umbral_destacado:
            return etiqueta_destacado
        # En pandas, NaN != NaN; si no es NaN pero tampoco cumple el umbral, está presente sin destacar
        if pd.notna(val):
            return etiqueta_secundario
        return etiqueta_sin_dato

    df_plot["_estado"] = df_plot[col_rango].map(_clasificar_estado)
    orden_estados = [etiqueta_destacado, etiqueta_secundario, etiqueta_sin_dato]

    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        data=df_plot,
        x=col_periodo,
        y=col_cantidad,
        hue="_estado",
        hue_order=orden_estados,
        palette={
            etiqueta_destacado: color_destacado,
            etiqueta_secundario: color_secundario,
            etiqueta_sin_dato: color_sin_dato,
        },
        dodge=False,
        ax=ax,
    )

    for i, row in enumerate(df_plot.itertuples()):
        cantidad = getattr(row, col_cantidad)
        rango = getattr(row, col_rango)
        if cantidad > 0 and pd.notna(rango):
            ax.text(
                i,
                cantidad + offset_y_texto,
                f"{prefijo_anotacion}{int(rango)}",
                ha="center",
                fontsize=8,
            )

    ax.tick_params(axis="x", rotation=rotacion_x)
    ax.set_ylim(0, df_plot[col_cantidad].max() + margen_ylim)
    ax.set_xlabel(etiqueta_x)
    ax.set_ylabel(etiqueta_y)
    ax.set_title(titulo, loc="left", fontsize=13, pad=24)
    ax.text(
        0,
        1.015,
        subtitulo,
        transform=ax.transAxes,
        fontsize=9,
        color=color_subtitulo,
        va="bottom",
    )
    ax.legend(title=None, loc=loc_leyenda, frameon=True)
    sns.despine()
    plt.tight_layout()

    destino = Path(ruta_salida)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destino, dpi=dpi, bbox_inches="tight")

    if mostrar:
        plt.show()

    return fig, ax
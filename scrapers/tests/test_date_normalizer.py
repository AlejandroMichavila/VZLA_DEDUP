from scrapers.normalizers.date import normalize_date


# --- Fechas completas -> ISO 8601 "YYYY-MM-DD" ---

def test_dia_mes_anio_con_barras():
    assert normalize_date("15/05/2024") == "2024-05-15"


def test_dia_mes_anio_con_guiones():
    assert normalize_date("15-05-2024") == "2024-05-15"


def test_iso_se_mantiene():
    assert normalize_date("2024-05-15") == "2024-05-15"


def test_formato_es_dia_primero_no_mes_primero():
    # Convención venezolana: 03/04/2024 es 3 de abril, no 4 de marzo.
    assert normalize_date("03/04/2024") == "2024-04-03"


def test_fecha_completa_con_mes_en_palabra():
    assert normalize_date("15 de mayo de 2024") == "2024-05-15"


# --- Fechas con hora -> ISO 8601 con tiempo ---

def test_fecha_con_hora():
    assert normalize_date("15/05/2024 14:30") == "2024-05-15T14:30:00"


# --- Fechas parciales (mes/año) -> rango primer..último día ---

def test_mes_anio_en_palabra():
    assert normalize_date("mayo 2024") == {"start": "2024-05-01", "end": "2024-05-31"}


def test_mes_de_anio_en_palabra():
    assert normalize_date("Mayo de 2024") == {"start": "2024-05-01", "end": "2024-05-31"}


def test_mes_anio_numerico():
    assert normalize_date("05/2024") == {"start": "2024-05-01", "end": "2024-05-31"}


def test_iso_anio_mes_parcial():
    assert normalize_date("2024-05") == {"start": "2024-05-01", "end": "2024-05-31"}


def test_rango_respeta_febrero_bisiesto():
    assert normalize_date("febrero 2024") == {"start": "2024-02-01", "end": "2024-02-29"}


def test_rango_respeta_febrero_no_bisiesto():
    assert normalize_date("febrero 2023") == {"start": "2023-02-01", "end": "2023-02-28"}


# --- Robustez: espacios, mayúsculas, variantes ---

def test_espacios_y_mayusculas():
    assert normalize_date("   MAYO    2024  ") == {"start": "2024-05-01", "end": "2024-05-31"}


def test_variante_setiembre():
    assert normalize_date("setiembre 2024") == {"start": "2024-09-01", "end": "2024-09-30"}


# --- Inválidas -> None, nunca excepción ---

def test_texto_no_fecha_devuelve_none():
    assert normalize_date("no es una fecha") is None


def test_cadena_vacia_devuelve_none():
    assert normalize_date("") is None


def test_none_devuelve_none():
    assert normalize_date(None) is None


def test_fecha_calendariamente_invalida_devuelve_none():
    assert normalize_date("32/13/2024") is None


def test_dia_invalido_devuelve_none():
    # 31 de febrero no existe.
    assert normalize_date("31/02/2024") is None

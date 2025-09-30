import pytest
import time
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains

URL = "https://coffee-cart.app/"
REPORTE_HTML = "reporte_prueba.html"

# -----------------------
# Hooks para generar reporte HTML
# -----------------------
def pytest_configure(config):
    config._htmlfile = open(REPORTE_HTML, "w", encoding="utf-8")
    config._htmlfile.write("<html><head><title>Reporte de Pruebas Coffee Cart</title></head><body>")
    config._htmlfile.write(f"<h1>Reporte de pruebas - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</h1><ul>")

def pytest_unconfigure(config):
    config._htmlfile.write("</ul></body></html>")
    config._htmlfile.close()

def pytest_runtest_logreport(report):
    if report.when == "call":
        status = "✅ PASÓ" if report.passed else "❌ FALLÓ"
        config = report.config
        config._htmlfile.write(f"<li>{report.nodeid}: {status}</li>")

# -----------------------
# Fixture del driver
# -----------------------
@pytest.fixture(scope="function")
def driver():
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    yield driver
    driver.quit()

# -----------------------
# Función auxiliar para capturas
# -----------------------
def guardar_captura(driver, nombre="captura.png"):
    driver.save_screenshot(nombre)

# -----------------------
# PRUEBAS ORIGINALES
# -----------------------
def test_agregar_cafe(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    cafe = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li div.cup-body")))
    cafe.click()
    carrito = driver.find_element(By.ID, "cart")
    guardar_captura(driver, "agregar_cafe.png")
    assert "americano" in carrito.text.lower()

def test_modificar_carrito(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    cafe = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li div.cup-body")))
    cafe.click()
    aumentar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#cart button.increase")))
    aumentar.click()
    carrito = driver.find_element(By.ID, "cart")
    guardar_captura(driver, "modificar.png")
    assert "2" in carrito.text

def test_eliminar_cafe(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    cafe = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li div.cup-body")))
    cafe.click()
    eliminar = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#cart button.remove")))
    eliminar.click()
    carrito = driver.find_element(By.ID, "cart")
    guardar_captura(driver, "eliminar.png")
    assert "americano" not in carrito.text.lower()

# -----------------------
# NUEVAS PRUEBAS DEL LISTADO
# -----------------------
def test_doble_clic_titulo(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    titulo = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li:nth-child(1) h4")))
    ActionChains(driver).double_click(titulo).perform()
    time.sleep(1)
    guardar_captura(driver, "doble_clic.png")
    assert any('\u4e00' <= c <= '\u9fff' for c in titulo.text), "El título no se tradujo al chino"

def test_clic_derecho_icono(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    icono = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "li:nth-child(1) img")))
    ActionChains(driver).context_click(icono).perform()
    guardar_captura(driver, "clic_derecho.png")
    assert "dialog" in driver.page_source.lower()

def test_hover_boton_pagar(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    pagar_btn = wait.until(EC.presence_of_element_located((By.ID, "checkout")))
    ActionChains(driver).move_to_element(pagar_btn).perform()
    time.sleep(1)
    guardar_captura(driver, "hover_pagar.png")
    assert "preview" in driver.page_source.lower() or "carrito" in driver.page_source.lower()

def test_popup_promocion(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    cafes = driver.find_elements(By.CSS_SELECTOR, "li div.cup-body")
    for i in range(3):
        cafes[i].click()
        time.sleep(0.5)
    guardar_captura(driver, "popup.png")
    assert "promo" in driver.page_source.lower() or "oferta" in driver.page_source.lower()

def test_ralentizacion_carrito(driver):
    driver.get(URL)
    wait = WebDriverWait(driver, 10)
    cafes = driver.find_elements(By.CSS_SELECTOR, "li div.cup-body")
    inicio = time.time()
    for i in range(8):  # >7 artículos
        cafes[i % len(cafes)].click()
    fin = time.time()
    guardar_captura(driver, "ralentizacion.png")
    assert (fin - inicio) >= 1, "No se detectó ralentización al superar 7 artículos"

def test_pagina_con_anuncios(driver):
    driver.get(URL + "?ad=1")
    guardar_captura(driver, "anuncios.png")
    assert "ad" in driver.page_source.lower() or "banner" in driver.page_source.lower()

def test_error_simulado(driver):
    driver.get(URL + "?breakable=1")
    wait = WebDriverWait(driver, 10)
    cafe = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li div.cup-body")))
    cafe.click()
    guardar_captura(driver, "error_simulado.png")
    assert "error" in driver.page_source.lower()

def test_devtools_placeholder():
    """
    Placeholder para pruebas de DevTools (grabador y rendimiento).
    Se recomienda realizarlas con Chrome DevTools Protocol manualmente.
    """
    assert True

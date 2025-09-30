# explorar_carrito.py
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

OUTFILE = "carrito.html"

def main():
    # inicializa Chrome (webdriver-manager descarga el chromedriver compatible)
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    # opcional: descomenta para ejecutar sin UI
    # options.add_argument("--headless=new")

    driver = webdriver.Chrome(service=service, options=options)

    try:
        driver.get("https://coffee-cart.app/")
        time.sleep(2)  # espera inicial a que cargue recursos

        # Intentar hacer click en el primer "producto" (varias estrategias)
        clicked = False
        selectors = [
            "li div.cup-body",     # estructura usada en ejemplos anteriores
            "button",              # botón genérico de añadir
            ".cup-body",           # otra variante
            "div[data-cy='product']"
        ]
        for sel in selectors:
            elems = driver.find_elements(By.CSS_SELECTOR, sel)
            if elems:
                try:
                    elems[0].click()
                    clicked = True
                    time.sleep(1)
                    print(f"✅ Click realizado en selector: {sel}")
                    break
                except Exception as e:
                    print(f"⚠️ Hubo un problema click en {sel}: {e}")

        if not clicked:
            print("⚠️ No se pudo hacer click en un producto con los selectores probados.")

        # Abrir el carrito: probar enlace con href /cart o texto 'cart'
        opened = False
        try:
            link = driver.find_element(By.CSS_SELECTOR, 'a[href="/cart"]')
            link.click()
            opened = True
            print("✅ Abierto carrito via a[href='/cart']")
        except Exception:
            # fallback por texto
            try:
                link = driver.find_element(By.LINK_TEXT, "cart (1)")
                link.click()
                opened = True
                print("✅ Abierto carrito via link text 'cart (1)'")
            except Exception as e:
                print("⚠️ No se pudo abrir carrito automáticamente:", e)

        time.sleep(2)

        # Intentar capturar el contenedor del carrito; fallback a page_source
        html = None
        try:
            # intenta selector conocido del app root o contenedor del cart
            possible = [
                "#app",
                "cart-view",
                "div[data-cy='cart']",
                "div.cart",
                "main"
            ]
            for p in possible:
                try:
                    el = driver.find_element(By.CSS_SELECTOR, p)
                    html = el.get_attribute("innerHTML")
                    print(f"✅ Capturado innerHTML desde: {p}")
                    break
                except Exception:
                    continue

        except Exception as e:
            print("⚠️ Error extrayendo innerHTML:", e)

        if not html:
            html = driver.page_source
            print("ℹ️ Usando page_source como fallback (página completa).")

        # Guardar en archivo
        ruta = os.path.join(os.getcwd(), OUTFILE)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"\n✅ HTML guardado en: {ruta}")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()

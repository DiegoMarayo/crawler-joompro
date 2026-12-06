import os
import re
from datetime import datetime

from playwright.sync_api import sync_playwright

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import (
    getSampleStyleSheet
)


def start_crawler(
    search_mode,
    image_path,
    search_text,
    max_price,
    variation_keywords,
    quantity=300
):

    # A quantidade é aplicada em cada tamanho antes da leitura do preço.
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        raise ValueError("A quantidade para cotação deve ser um número inteiro.")

    if quantity <= 0:
        raise ValueError("A quantidade para cotação deve ser maior que zero.")

    # =========================
    # OUTPUTS
    # =========================

    os.makedirs(
        "outputs",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    output_file = (
        f"outputs/resultados_{timestamp}.pdf"
    )

    # =========================
    # PLAYWRIGHT
    # =========================

    with sync_playwright() as p:

        context = p.chromium.launch_persistent_context(
            user_data_dir="ChromeBotProfile",
            channel="chrome",
            headless=False,
            slow_mo=50
        )

        page = context.new_page()

        page.goto(
            "https://joom.pro/pt-br/search"
        )

        page.wait_for_load_state(
            "networkidle"
        )

        # =========================
        # BUSCA IMAGEM
        # =========================

        if search_mode == "image":

            print("\nModo imagem")

            page.locator(
                'button[class^="ImageSearchButton_button__"]'
            ).click()

            page.wait_for_timeout(1500)

            input_file = page.locator(
                'input[type="file"][aria-label="File"]'
            )

            print("Campo de upload encontrado:", input_file.count())

            input_file.set_input_files(image_path)

            print("Imagem enviada:", image_path)

            page.wait_for_timeout(4000)

        # =========================
        # BUSCA TEXTO
        # =========================

        else:

            print("\nModo texto")

            search_input = page.locator(
                'input[class^="SearchBar_input__"]'
            )

            search_input.fill(
                search_text
            )

            page.keyboard.press(
                "Enter"
            )

            page.wait_for_timeout(4000)

        # =========================
        # FILTRO PREÇO
        # =========================

        if max_price:

            try:

                page.locator(
                    '[data-chip-id="minPrice"]'
                ).click()

                page.wait_for_timeout(1000)

                page.locator(
                    'input[name="max"]'
                ).nth(1).fill(
                    str(max_price)
                )

                page.keyboard.press(
                    "Enter"
                )

                print(
                    f"\nPreço máximo: "
                    f"{max_price}"
                )

                page.wait_for_timeout(3000)

            except Exception as e:

                print(
                    "Erro filtro preço:",
                    e
                )

        # =========================
        # MOSTRAR MAIS
        # =========================

        while True:

            try:

                button = page.get_by_text(
                    "Mostrar mais"
                )

                if button.count() > 0:

                    button.last.scroll_into_view_if_needed()

                    page.wait_for_timeout(500)

                    button.last.click(
                        force=True
                    )

                    print(
                        "Mostrar mais clicado!"
                    )

                    page.wait_for_timeout(3000)

                else:

                    break

            except:

                break

        # =========================
        # PRODUTOS
        # =========================

        products = page.locator(
            'a[class^="ProductLite_content__"][href*="/products/"]'
        )

        count = products.count()

        print(
            f"\nProdutos encontrados: "
            f"{count}"
        )

        results = []

        # =========================
        # LOOP PRODUTOS
        # =========================

        for i in range(count):

            try:

                product = products.nth(i)

                product_link = product.get_attribute(
                    "href"
                )

                if not product_link:
                    continue

                full_link = (
                    f"https://joom.pro"
                    f"{product_link}"
                )

                name = product.locator(
                    '[class^="ProductLite_name__"]'
                ).text_content()

                print(
                    "\n" + "=" * 60
                )

                print(
                    f"Produto {i + 1}"
                )

                print(name)

                print(full_link)

                product_page = (
                    context.new_page()
                )

                product_page.goto(
                    full_link
                )

                product_page.wait_for_timeout(
                    2500
                )

                # =========================
                # PEDIDO PADRÃO
                # =========================

                try:

                    standard_order = (
                        product_page.locator(
                            'input[value="sea"]'
                        )
                    )

                    if standard_order.count() > 0:

                        standard_order.check()

                        print(
                            "Pedido padrão selecionado!"
                        )

                        product_page.wait_for_timeout(
                            1000
                        )

                except Exception as e:

                    print(
                        "Erro pedido padrão:",
                        e
                    )

                # =========================
                # EXPANDIR SEÇÕES DE VARIAÇÕES
                # =========================

                def expand_section_by_title(title):
                    sections = product_page.locator(
                        'div[class^="ProductVariations_section__"]'
                    )

                    for section_index in range(sections.count()):
                        section = sections.nth(section_index)
                        heading = section.locator("h2").first

                        if heading.count() == 0:
                            continue

                        if heading.inner_text().strip().lower() != title.lower():
                            continue

                        show_all = section.get_by_role(
                            "button",
                            name=re.compile(r"Mostrar tudo", re.I)
                        )

                        if show_all.count() > 0 and show_all.first.is_visible():
                            show_all.first.scroll_into_view_if_needed()
                            show_all.first.click()
                            product_page.wait_for_timeout(700)

                        return

                try:
                    expand_section_by_title("Cor")
                    expand_section_by_title("Tamanho")
                except Exception as e:
                    print("Erro ao expandir seções:", e)

                # =========================
                # CAPTURAR CORES, TAMANHOS E PREÇOS
                # =========================

                color_section = product_page.locator(
                    'div[class^="Attributes_colors__"]'
                )

                variation_buttons = color_section.locator(
                    'button[class^="AttributeItem_button__"]'
                )

                variation_count = variation_buttons.count()

                print(f"\\nVariações encontradas: {variation_count}")

                all_prices = []

                # Captura os nomes primeiro. Assim não dependemos de
                # referências de elementos que podem ser recriados pelo React.
                variation_names = []

                for j in range(variation_count):
                    button = variation_buttons.nth(j)
                    name_locator = button.locator(
                        '[class^="AttributeItem_value__"]'
                    )

                    if name_locator.count() > 0:
                        variation_names.append(
                            name_locator.inner_text().strip()
                        )

                # Processa todas as cores ou somente as palavras solicitadas.
                if variation_keywords:
                    selected_names = [
                        name for name in variation_names
                        if any(
                            keyword.strip().lower() in name.lower()
                            for keyword in variation_keywords
                            if keyword.strip()
                        )
                    ]
                else:
                    selected_names = variation_names

                print(
                    f"Variações que serão analisadas: "
                    f"{len(selected_names)}"
                )

                for j, variation_name in enumerate(selected_names):

                    try:
                        # Reconsulta os botões em cada iteração porque a
                        # interface pode atualizar o DOM após cada clique.
                        current_buttons = product_page.locator(
                            'div[class^="Attributes_colors__"] '
                            'button[class^="AttributeItem_button__"]'
                        )

                        target_button = None

                        for button_index in range(current_buttons.count()):
                            candidate = current_buttons.nth(button_index)
                            candidate_name = candidate.locator(
                                '[class^="AttributeItem_value__"]'
                            ).inner_text().strip()

                            if candidate_name == variation_name:
                                target_button = candidate
                                break

                        if target_button is None:
                            print(
                                f"Variação não localizada: {variation_name}"
                            )
                            continue

                        print(
                            f"\\nVariação {j + 1}/"
                            f"{len(selected_names)}: {variation_name}"
                        )

                        target_button.scroll_into_view_if_needed()
                        target_button.click()

                        # Aguarda o React atualizar a tabela da variação.
                        product_page.wait_for_timeout(900)

                        # Expande os tamanhos, caso exista "Mostrar tudo".
                        expand_section_by_title("Tamanho")

                        # Localiza a seção Tamanho pelo título.
                        size_section = None
                        sections = product_page.locator(
                            'div[class^="ProductVariations_section__"]'
                        )

                        for section_index in range(sections.count()):
                            candidate_section = sections.nth(section_index)
                            heading = candidate_section.locator("h2").first

                            if (
                                heading.count() > 0
                                and heading.inner_text().strip().lower() == "tamanho"
                            ):
                                size_section = candidate_section
                                break

                        if size_section is None:
                            print("Seção de tamanhos não encontrada.")
                            continue

                        size_rows = size_section.locator(
                            '[class^="AttributesTable_row__"]'
                        )

                        rows_count = size_rows.count()
                        print(f"Tamanhos encontrados: {rows_count}")

                        for k in range(rows_count):
                            try:
                                row = size_rows.nth(k)

                                size_locator = row.locator(
                                    '[class^="Row_name__"]'
                                )
                                price_locator = row.locator(
                                    '[class^="Row_price__"]'
                                )

                                if (
                                    size_locator.count() == 0
                                    or price_locator.count() == 0
                                ):
                                    continue

                                size = size_locator.inner_text().strip()

                                # Define a quantidade solicitada ANTES de capturar
                                # o preço, pois o JoomPro aplica descontos por faixa.
                                quantity_input = row.locator("input").first

                                if quantity_input.count() == 0:
                                    print(
                                        f"  Quantidade não disponível para "
                                        f"{variation_name} / {size}. "
                                        "Preço não será considerado."
                                    )
                                    continue

                                quantity_input.scroll_into_view_if_needed()
                                quantity_input.fill(str(quantity))
                                product_page.wait_for_timeout(900)

                                # Reconsulta o preço depois da atualização da quantidade.
                                price_locator = row.locator(
                                    '[class^="Row_price__"]'
                                )
                                price_text = price_locator.inner_text().strip()

                                print(
                                    f"  Quantidade definida: {quantity} | "
                                    f"{variation_name} / {size}"
                                )

                                # Converte "R$ 1.234,56" em 1234.56.
                                clean_price = re.sub(
                                    r"[^0-9,.-]",
                                    "",
                                    price_text
                                ).replace(".", "").replace(",", ".")

                                if not clean_price:
                                    continue

                                price_value = float(clean_price)

                                print(
                                    f"  Tamanho: {size} | "
                                    f"Preço: R$ {price_value:.2f}"
                                )

                                all_prices.append({
                                    "variation": variation_name,
                                    "size": size,
                                    "price": price_value
                                })

                            except Exception as e:
                                print(
                                    f"Erro ao ler tamanho {k + 1} "
                                    f"da variação {variation_name}: {e}"
                                )

                    except Exception as e:
                        print(
                            f"Erro ao processar variação "
                            f"{variation_name}: {e}"
                        )

                # =========================
                # MELHOR PREÇO
                # =========================

                if all_prices:

                    best_price = min(
                        all_prices,
                        key=lambda x:
                        x["price"]
                    )

                    print(
                        "\n===================="
                    )

                    print(
                        "MELHOR PREÇO"
                    )

                    print(
                        "===================="
                    )

                    print(
                        f"Variação: "
                        f"{best_price['variation']}"
                    )

                    print(
                        f"Tamanho: "
                        f"{best_price['size']}"
                    )

                    print(
                        f"Preço: "
                        f"R$ "
                        f"{best_price['price']}"
                    )

                    results.append({

                        "name":
                            name,

                        "variation":
                            best_price["variation"],

                        "price":
                            best_price["price"],

                        "size":
                            best_price["size"],

                        "quantity":
                            quantity,

                        "link":
                            full_link
                    })

                product_page.close()

            except Exception as e:

                print(
                    f"\nErro produto "
                    f"{i + 1}: {e}"
                )

                continue

        # =========================
        # ORDENAR RESULTADOS
        # =========================

        results = sorted(
            results,
            key=lambda x:
            x["price"]
        )

        # =========================
        # TERMINAL
        # =========================

        print(
            "\nTOP OFERTAS JOOM"
        )

        for result in results:

            print(
                "\n" + "=" * 60
            )

            print(
                f"Produto: "
                f"{result['name']}"
            )

            print(
                f"Variação: "
                f"{result['variation']}"
            )

            print(
                f"Preço: "
                f"R$ {result['price']}"
            )

            print(
                f"Tamanho: "
                f"{result['size']}"
            )

            print(
                f"Quantidade cotada: "
                f"{result['quantity']}"
            )

            print(
                f"Link: "
                f"{result['link']}"
            )

        # =========================
        # PDF
        # =========================

        doc = SimpleDocTemplate(
            output_file
        )

        styles = (
            getSampleStyleSheet()
        )

        elements = []

        title = Paragraph(
            "TOP OFERTAS JOOM",
            styles['Title']
        )

        elements.append(title)

        elements.append(
            Spacer(1, 20)
        )

        for result in results:

            text = f'''
            <b>Produto:</b>
            {result["name"]}<br/><br/>

            <b>Variação:</b>
            {result["variation"]}<br/><br/>

            <b>Preço:</b>
            R$ {result["price"]}<br/><br/>

            <b>Tamanho:</b>
            {result["size"]}<br/><br/>

            <b>Quantidade cotada:</b>
            {result["quantity"]}<br/><br/>

            <b>Link:</b>
            {result["link"]}
            '''

            paragraph = Paragraph(
                text,
                styles['BodyText']
            )

            elements.append(
                paragraph
            )

            elements.append(
                Spacer(1, 20)
            )

        doc.build(elements)

        print(
            f"\nPDF salvo em:"
        )

        print(output_file)

        context.close()
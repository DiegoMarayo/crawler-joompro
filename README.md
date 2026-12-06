# JoomBot — JoomPro Product Research & Price Quotation

Aplicação desktop desenvolvida em **Python** para automatizar pesquisas de produtos no **JoomPro**, consultar variações e tamanhos e comparar preços conforme a quantidade informada.

O projeto utiliza uma interface gráfica com CustomTkinter e automação de navegador com Playwright. Ao final da pesquisa, os resultados são organizados em um relatório PDF.

> Projeto desenvolvido para apoiar a pesquisa e cotação de produtos. Os preços e condições exibidos podem mudar conforme disponibilidade, quantidade, região, frete e atualizações da plataforma. Sempre confirme as condições diretamente no JoomPro antes de realizar uma compra.

## Funcionalidades

- Pesquisa de produtos por **imagem**.
- Pesquisa de produtos por **texto**.
- Aplicação de filtro de **preço máximo**.
- Filtragem de variações por palavras-chave.
- Leitura das opções de cores e tamanhos disponíveis no produto.
- Definição de uma **quantidade para cotação** antes da leitura dos preços, considerando os descontos por volume apresentados pela página.
- Comparação dos preços coletados para identificar a opção de menor valor.
- Geração de relatório em PDF com os resultados da pesquisa.
- Interface gráfica desktop em tema escuro.

## Tecnologias utilizadas

- **Python** — linguagem principal.
- **CustomTkinter** — interface gráfica.
- **Playwright** — automação do navegador.
- **ReportLab** — geração dos relatórios PDF.
- **Google Chrome** — navegador utilizado na automação.

## Estrutura do projeto

```text
crawler-joompro/
├── crawler.py          # Lógica de automação e coleta de preços
├── gui.py              # Interface gráfica
├── crawler.spec        # Configuração PyInstaller do crawler
├── app.spec            # Configuração PyInstaller da aplicação
├── .gitignore
└── README.md
```

Pastas como `.venv/`, `build/`, `dist/`, `ChromeBotProfile/` e `outputs/` são geradas localmente durante o desenvolvimento ou execução e não precisam ser versionadas.

## Requisitos

- Python 3.10 ou superior.
- Google Chrome instalado.
- Conexão com a internet.
- Acesso ao JoomPro.

## Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/DiegoMarayo/crawler-joompro.git
cd crawler-joompro
```

### 2. Crie e ative um ambiente virtual

**Windows — PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se estiver usando o Prompt de Comando (CMD):

```bat
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install customtkinter playwright reportlab
```

### 4. Instale os componentes do Playwright

```bash
playwright install chromium
```

O projeto configura o Playwright para abrir o Google Chrome instalado no computador (`channel="chrome"`). Portanto, mantenha o Chrome instalado e atualizado.

## Como executar

Com o ambiente virtual ativado, execute:

```bash
python gui.py
```

A janela do JoomBot será aberta.

## Como utilizar

1. Escolha o modo de pesquisa: **image** ou **text**.
2. Para pesquisa por imagem, selecione o arquivo de imagem do produto.
3. Para pesquisa por texto, informe o nome ou os termos do produto.
4. Informe o preço máximo desejado.
5. Informe a quantidade que será utilizada na cotação.
6. Opcionalmente, informe palavras-chave para filtrar as variações, separadas por vírgula.
7. Clique em **INICIAR BUSCA**.

O navegador será aberto para executar a pesquisa. Aguarde a automação concluir a leitura dos produtos e das variações.

### Sobre a quantidade da cotação

A quantidade informada é aplicada às opções de tamanho encontradas antes da captura do preço. Isso é importante porque o JoomPro pode apresentar preços unitários diferentes conforme a faixa de quantidade.

A comparação considera os valores exibidos pela plataforma após a aplicação da quantidade solicitada. A disponibilidade e as faixas de desconto podem variar entre produtos e variações.

## Relatórios

Os relatórios PDF são gerados automaticamente na pasta:

```text
outputs/
```

Cada execução gera um arquivo com data e horário no nome, facilitando a identificação das cotações.


## Observações e limitações

- O funcionamento depende da estrutura das páginas do JoomPro. Alterações no site podem exigir atualização dos seletores utilizados pelo crawler.
- Os preços coletados representam o que estava visível no momento da consulta; não constituem garantia de preço ou disponibilidade.
- A automação depende de conexão com a internet e do funcionamento do JoomPro.
- Utilize a ferramenta respeitando os termos, limites e regras de uso da plataforma.
- O projeto não realiza compras nem pagamentos; sua finalidade é apoiar pesquisa e cotação.

## Próximas melhorias

- Exibir o progresso da pesquisa diretamente na interface.
- Permitir configurar filtros adicionais.
- Melhorar o tratamento de falhas e mudanças na página.
- Exportar os resultados também para CSV ou Excel.
- Organizar o histórico de cotações.

## Autor

**Diego Marayo**

GitHub: [@DiegoMarayo](https://github.com/DiegoMarayo)

Repositório: [crawler-joompro](https://github.com/DiegoMarayo/crawler-joompro)

---

Se este projeto for útil, considere deixar uma ⭐ no repositório.

# validador-cadastros

Projeto simples em Python para validar uma base de clientes privados e órgãos públicos usada por uma área comercial (prospecção, licitação e pós-vendas). Ele lê um arquivo CSV com dados cadastrais, identifica erros ou pendências de contato e gera uma planilha Excel pronta para conferência.

## O que o script verifica

- Se a razão social está preenchida.
- Se o CNPJ tem 14 dígitos, não repete o mesmo número e passa no cálculo dos dígitos verificadores (formatando como `00.000.000/0000-00`).
- Se um CNPJ válido aparece duplicado na base.
- Se o e-mail é válido (sem espaços, com `@` e `.`), convertendo para letras minúsculas.
- Se o telefone tem 10 ou 11 dígitos, aplicando a máscara `(00) 0000-0000` ou `(00) 00000-0000`.
- Quantos dias se passaram desde o `ultimo_contato` até a data atual, sinalizando necessidade de follow-up quando passa de 30 dias.

Com base nisso, cada cadastro recebe um status final na ordem `Duplicado`, `Incompleto`, `Follow-up` ou `Regular`, e o resultado é salvo no arquivo `relatorio_cadastros.xlsx` com as abas `Resumo` e `Cadastros`.

> Observação: todos os registros presentes no arquivo `clientes.csv` são 100% fictícios, criados apenas para fins de estudo e teste.

## Estrutura do projeto

- `clientes.csv` — base fictícia de entrada (separada por `;` em UTF-8).
- `main.py` — script principal de validação e geração do relatório.
- `requirements.txt` — dependência externa (`openpyxl`).
- `.gitignore` — ignora `__pycache__/` e `.venv/`.

## Como instalar e rodar no Windows (PowerShell)

1. Crie e ative o ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instale a dependência:

```powershell
pip install -r requirements.txt
```

3. Execute o validador:

```powershell
python main.py
```

Ao final, o resumo aparece no terminal e o arquivo `relatorio_cadastros.xlsx` é criado na raiz da pasta.

## Exemplo da aba Cadastros

![Aba Cadastros do relatorio_cadastros.xlsx](cadastros.png)

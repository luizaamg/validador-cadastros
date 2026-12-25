# validador-cadastros

Projeto simples em Python para validar e padronizar uma base de clientes privados e órgãos públicos usada por uma área comercial (prospecção, licitação e pós-vendas). Ele lê um arquivo CSV com dados cadastrais, aplica regras de negócio para detectar inconsistências ou pendências de contato e gera uma planilha Excel pronta para conferência.

## O que o script verifica

- Se a razão social está preenchida.
- Se o CNPJ tem 14 dígitos, não repete o mesmo número e passa no cálculo dos dígitos verificadores (formatando como `00.000.000/0000-00`).
- Se um CNPJ válido aparece duplicado na base (mesmo com formatações diferentes).
- Se o e-mail é válido (sem espaços, com `@` e `.`), convertendo para letras minúsculas.
- Se o telefone tem 10 ou 11 dígitos, aplicando a máscara `(00) 0000-0000` ou `(00) 00000-0000`.
- Quantos dias se passaram desde o `ultimo_contato` até a data atual, sinalizando necessidade de follow-up quando passa de 30 dias.

### Ordem de prioridade do status

Cada registro recebe exatamente um status final nesta ordem:

1. **Duplicado** — o CNPJ válido já apareceu anteriormente na base.
2. **Incompleto** — há algum campo obrigatório ausente ou inválido (razão social, CNPJ, e-mail, telefone ou data).
3. **Follow-up** — todos os dados estão corretos, mas o último contato ocorreu há mais de 30 dias.
4. **Regular** — cadastro completo, único e com contato recente.

O resultado é salvo no arquivo `relatorio_cadastros.xlsx` com as abas `Resumo` e `Cadastros`.

> Observação: todos os registros presentes no arquivo `clientes.csv` são 100% fictícios, criados apenas para fins de estudo e teste.

## Estrutura do projeto

- `clientes.csv` — base fictícia de entrada (separada por `;` em UTF-8).
- `main.py` — script principal de validação e geração do relatório.
- `test_validacoes.py` — testes unitários básicos com `unittest`.
- `requirements.txt` — dependência externa (`openpyxl`).
- `LICENSE` — licença MIT.
- `.gitignore` — ignora `__pycache__/`, `.venv/` e `relatorio_cadastros.xlsx`.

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

4. Para rodar os testes unitários:

```powershell
python -m unittest test_validacoes.py -v
```

## Exemplo de saída no terminal

```text
Resumo da validacao de cadastros:
- Total de cadastros: 10
- Regulares: 3
- Incompletos: 4
- Duplicados: 1
- Precisando de follow-up: 2
Planilha relatorio_cadastros.xlsx gerada com sucesso.
```

## Exemplo da planilha gerada

### Aba Resumo

![Aba Resumo do relatorio_cadastros.xlsx](resumo.png)

### Aba Cadastros

![Aba Cadastros do relatorio_cadastros.xlsx](cadastros.png)

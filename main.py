import csv
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill


def limpar_numeros(texto):
    numeros = ""
    for caractere in texto:
        if caractere.isdigit():
            numeros = numeros + caractere
    return numeros


def calcular_digito_cnpj(trecho, pesos):
    soma = 0
    for indice in range(len(trecho)):
        soma = soma + int(trecho[indice]) * pesos[indice]
    resto = soma % 11
    if resto < 2:
        return "0"
    return str(11 - resto)


def validar_cnpj(cnpj_texto):
    cnpj_limpo = limpar_numeros(cnpj_texto)
    if len(cnpj_limpo) != 14:
        return False, ""
    if cnpj_limpo == cnpj_limpo[0] * 14:
        return False, ""
    pesos_primeiro = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos_segundo = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    digito_um = calcular_digito_cnpj(cnpj_limpo[:12], pesos_primeiro)
    digito_dois = calcular_digito_cnpj(cnpj_limpo[:12] + digito_um, pesos_segundo)
    if cnpj_limpo[12] == digito_um and cnpj_limpo[13] == digito_dois:
        return True, cnpj_limpo
    return False, ""


def formatar_cnpj(cnpj_limpo):
    return f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}"


def validar_email(email_texto):
    email_limpo = email_texto.strip().lower()
    if email_limpo == "":
        return False, ""
    if " " not in email_limpo and "@" in email_limpo and "." in email_limpo:
        return True, email_limpo
    return False, email_limpo


def validar_e_formatar_telefone(telefone_texto):
    telefone_limpo = limpar_numeros(telefone_texto)
    if len(telefone_limpo) == 10:
        formatado = f"({telefone_limpo[:2]}) {telefone_limpo[2:6]}-{telefone_limpo[6:]}"
        return True, formatado
    if len(telefone_limpo) == 11:
        formatado = f"({telefone_limpo[:2]}) {telefone_limpo[2:7]}-{telefone_limpo[7:]}"
        return True, formatado
    return False, telefone_texto.strip()


def calcular_dias_sem_contato(data_texto, data_hoje):
    texto = data_texto.strip()
    if texto == "":
        return None
    try:
        data_contato = datetime.strptime(texto, "%Y-%m-%d").date()
        return (data_hoje - data_contato).days
    except ValueError:
        return None


def validar_cadastros(caminho_csv):
    cadastros_revisados = []
    cnpjs_vistos = []
    data_hoje = datetime.now().date()

    with open(caminho_csv, mode="r", encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        for linha in leitor:
            pendencias = []
            tem_incompleto = False
            duplicado = False
            precisa_followup = False

            identificador = linha["id"].strip()
            razao_social = linha["razao_social"].strip()
            tipo_entidade = linha["tipo_entidade"].strip()
            cnpj_original = linha["cnpj"].strip()
            email_original = linha["email"].strip()
            telefone_original = linha["telefone"].strip()
            etapa_comercial = linha["etapa_comercial"].strip()
            ultimo_contato = linha["ultimo_contato"].strip()

            if razao_social == "":
                tem_incompleto = True
                pendencias.append("razão social ausente")

            cnpj_limpo_bruto = limpar_numeros(cnpj_original)
            if cnpj_limpo_bruto == "":
                tem_incompleto = True
                cnpj_final = ""
                pendencias.append("CNPJ ausente")
            else:
                cnpj_valido, cnpj_limpo = validar_cnpj(cnpj_original)
                if cnpj_valido:
                    cnpj_final = formatar_cnpj(cnpj_limpo)
                    if cnpj_limpo in cnpjs_vistos:
                        duplicado = True
                        pendencias.append("CNPJ duplicado")
                    else:
                        cnpjs_vistos.append(cnpj_limpo)
                else:
                    tem_incompleto = True
                    cnpj_final = cnpj_original
                    pendencias.append("CNPJ inválido")

            email_valido, email_final = validar_email(email_original)
            if not email_valido:
                tem_incompleto = True
                if email_original == "":
                    pendencias.append("e-mail ausente")
                else:
                    pendencias.append("e-mail inválido")

            telefone_valido, telefone_final = validar_e_formatar_telefone(telefone_original)
            if not telefone_valido:
                tem_incompleto = True
                if limpar_numeros(telefone_original) == "":
                    pendencias.append("telefone ausente")
                else:
                    pendencias.append("telefone inválido")

            dias_sem_contato = calcular_dias_sem_contato(ultimo_contato, data_hoje)
            if dias_sem_contato is None:
                tem_incompleto = True
                dias_texto = "-"
                pendencias.append("data de último contato inválida")
            else:
                dias_texto = dias_sem_contato
                if dias_sem_contato > 30:
                    precisa_followup = True
                    pendencias.append("mais de 30 dias sem contato")

            if duplicado:
                status = "Duplicado"
            elif tem_incompleto:
                status = "Incompleto"
            elif precisa_followup:
                status = "Follow-up"
            else:
                status = "Regular"

            if len(pendencias) > 0:
                texto_pendencias = ", ".join(pendencias)
            else:
                texto_pendencias = "Nenhuma"

            cadastros_revisados.append({
                "id": identificador,
                "razao_social": razao_social,
                "tipo_entidade": tipo_entidade,
                "cnpj": cnpj_final,
                "email": email_final,
                "telefone": telefone_final,
                "etapa_comercial": etapa_comercial,
                "ultimo_contato": ultimo_contato,
                "dias_sem_contato": dias_texto,
                "status": status,
                "pendencias": texto_pendencias
            })

    return cadastros_revisados


def calcular_resumo(cadastros):
    total = len(cadastros)
    regulares = 0
    incompletos = 0
    duplicados = 0
    followup = 0

    for item in cadastros:
        if item["status"] == "Regular":
            regulares = regulares + 1
        elif item["status"] == "Incompleto":
            incompletos = incompletos + 1
        elif item["status"] == "Duplicado":
            duplicados = duplicados + 1
        elif item["status"] == "Follow-up":
            followup = followup + 1

    return {
        "total": total,
        "regulares": regulares,
        "incompletos": incompletos,
        "duplicados": duplicados,
        "followup": followup
    }


def ajustar_largura_colunas(aba):
    for coluna in aba.columns:
        maior_tamanho = 0
        letra_coluna = coluna[0].column_letter
        for celula in coluna:
            valor = str(celula.value)
            if len(valor) > maior_tamanho:
                maior_tamanho = len(valor)
        aba.column_dimensions[letra_coluna].width = maior_tamanho + 4


def gerar_planilha(cadastros, resumo, caminho_saida):
    planilha = openpyxl.Workbook()

    aba_resumo = planilha.active
    aba_resumo.title = "Resumo"

    fonte_negrito = Font(bold=True)
    aba_resumo.append(["Indicador", "Quantidade"])
    for celula in aba_resumo[1]:
        celula.font = fonte_negrito

    linhas_resumo = [
        ["Total de cadastros", resumo["total"]],
        ["Regulares", resumo["regulares"]],
        ["Incompletos", resumo["incompletos"]],
        ["Duplicados", resumo["duplicados"]],
        ["Precisando de follow-up", resumo["followup"]]
    ]
    for linha in linhas_resumo:
        aba_resumo.append(linha)

    ajustar_largura_colunas(aba_resumo)

    aba_cadastros = planilha.create_sheet(title="Cadastros")
    cabecalho = [
        "ID",
        "Razão Social",
        "Tipo de Entidade",
        "CNPJ",
        "E-mail",
        "Telefone",
        "Etapa Comercial",
        "Último Contato",
        "Dias Sem Contato",
        "Status",
        "Pendências"
    ]
    aba_cadastros.append(cabecalho)
    for celula in aba_cadastros[1]:
        celula.font = fonte_negrito

    cores_status = {
        "Regular": PatternFill(start_color="D9EAD3", end_color="D9EAD3", fill_type="solid"),
        "Follow-up": PatternFill(start_color="FFF2CC", end_color="FFF2CC", fill_type="solid"),
        "Incompleto": PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid"),
        "Duplicado": PatternFill(start_color="F4CCCC", end_color="F4CCCC", fill_type="solid")
    }

    for item in cadastros:
        aba_cadastros.append([
            item["id"],
            item["razao_social"],
            item["tipo_entidade"],
            item["cnpj"],
            item["email"],
            item["telefone"],
            item["etapa_comercial"],
            item["ultimo_contato"],
            item["dias_sem_contato"],
            item["status"],
            item["pendencias"]
        ])
        celula_status = aba_cadastros.cell(row=aba_cadastros.max_row, column=10)
        if item["status"] in cores_status:
            celula_status.fill = cores_status[item["status"]]

    ajustar_largura_colunas(aba_cadastros)
    planilha.save(caminho_saida)


def main():
    try:
        cadastros = validar_cadastros("clientes.csv")
    except FileNotFoundError:
        print("Erro: arquivo clientes.csv nao encontrado na pasta atual.")
        return

    resumo = calcular_resumo(cadastros)

    print("Resumo da validacao de cadastros:")
    print(f"- Total de cadastros: {resumo['total']}")
    print(f"- Regulares: {resumo['regulares']}")
    print(f"- Incompletos: {resumo['incompletos']}")
    print(f"- Duplicados: {resumo['duplicados']}")
    print(f"- Precisando de follow-up: {resumo['followup']}")

    try:
        gerar_planilha(cadastros, resumo, "relatorio_cadastros.xlsx")
        print("Planilha relatorio_cadastros.xlsx gerada com sucesso.")
    except PermissionError:
        print("Erro: feche o arquivo relatorio_cadastros.xlsx antes de gerar novamente.")


if __name__ == "__main__":
    main()

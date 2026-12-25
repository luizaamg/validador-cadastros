import unittest
from main import (
    limpar_numeros,
    validar_cnpj,
    formatar_cnpj,
    validar_email,
    validar_e_formatar_telefone
)


class TestValidacoes(unittest.TestCase):
    def test_limpar_numeros(self):
        self.assertEqual(limpar_numeros("12.345.678/0001-95"), "12345678000195")
        self.assertEqual(limpar_numeros("(11) 98765-4321"), "11987654321")

    def test_validar_cnpj_valido_e_invalido(self):
        valido, limpo = validar_cnpj("12.345.678/0001-95")
        self.assertTrue(valido)
        self.assertEqual(formatar_cnpj(limpo), "12.345.678/0001-95")

        invalido_dv, _ = validar_cnpj("67.890.123/0001-00")
        self.assertFalse(invalido_dv)

        invalido_repetido, _ = validar_cnpj("11.111.111/1111-11")
        self.assertFalse(invalido_repetido)

    def test_validar_email(self):
        valido, email = validar_email("  COMERCIAL@TECHSUL.COM.BR ")
        self.assertTrue(valido)
        self.assertEqual(email, "comercial@techsul.com.br")

        invalido_sem_arroba, _ = validar_email("atendimento.autarquia.gov.br")
        self.assertFalse(invalido_sem_arroba)

        invalido_vazio, _ = validar_email("")
        self.assertFalse(invalido_vazio)

    def test_validar_e_formatar_telefone(self):
        ok_fixo, fixo = validar_e_formatar_telefone("3133445566")
        self.assertTrue(ok_fixo)
        self.assertEqual(fixo, "(31) 3344-5566")

        ok_cel, cel = validar_e_formatar_telefone("21998877665")
        self.assertTrue(ok_cel)
        self.assertEqual(cel, "(21) 99887-7665")

        curto, _ = validar_e_formatar_telefone("119888")
        self.assertFalse(curto)


if __name__ == "__main__":
    unittest.main()

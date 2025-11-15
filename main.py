from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
import csv

@dataclass
class Property:
    tipo: str
    quartos: int
    vagas: int
    tem_criancas: bool

def to_currency(value: Decimal) -> str:
    rounded = value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return f"R$ {rounded}"

class Budget:
    def __init__(self, prop: Property, contrato_parcelas: int = 1):
        self.prop = prop
        if contrato_parcelas < 1 or contrato_parcelas > 5:
            raise ValueError("Contrato pode ser parcelado entre 1 e 5 vezes.")
        self.contrato_valor = Decimal('2000.00')
        self.contrato_parcelas = contrato_parcelas

    def calcular_aluguel(self) -> Decimal:
        tipo = self.prop.tipo.lower()
        quartos = self.prop.quartos
        vagas = self.prop.vagas

        if tipo == 'apartamento':
            base = Decimal('700.00')
            if quartos == 2:
                base += Decimal('200.00')
            vagas_valor = Decimal('300.00') * Decimal(vagas)

        elif tipo == 'casa':
            base = Decimal('900.00')
            if quartos == 2:
                base += Decimal('250.00')
            vagas_valor = Decimal('300.00') * Decimal(vagas)

        elif tipo in ('estudio', 'estúdio'):
            base = Decimal('1200.00')
            if vagas <= 0:
                vagas_valor = Decimal('0.00')
            elif vagas == 1:
                vagas_valor = Decimal('60.00')
            else:
                vagas_valor = Decimal('250.00') + Decimal('60.00') * Decimal(vagas - 2)

        else:
            raise ValueError("Tipo de imóvel inválido. Use 'apartamento', 'casa' ou 'estudio'.")

        aluguel = base + vagas_valor

        if tipo == 'apartamento' and not self.prop.tem_criancas:
            desconto = (aluguel * Decimal('0.05')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            aluguel = aluguel - desconto

        return aluguel.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def parcela_contrato(self) -> Decimal:
        parcela = (self.contrato_valor / Decimal(self.contrato_parcelas))
        return parcela.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

    def gerar_parcelas_12_meses(self):
        aluguel = self.calcular_aluguel()
        parcela_contrato = self.parcela_contrato()
        meses = []
        for mes in range(1, 13):
            if mes <= self.contrato_parcelas:
                contr = parcela_contrato
            else:
                contr = Decimal('0.00')
            total = (aluguel + contr).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            meses.append({
                'mes': mes,
                'aluguel_mensal': aluguel,
                'parcela_contrato': contr,
                'total_mes': total
            })
        return meses

class CSVGenerator:
    @staticmethod
    def salvar_csv(parcelas, filename='orcamento_12_parcelas.csv'):
        fieldnames = ['mes', 'aluguel_mensal', 'parcela_contrato', 'total_mes']
        with open(filename, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for p in parcelas:
                writer.writerow({
                    'mes': p['mes'],
                    'aluguel_mensal': f"{p['aluguel_mensal']:.2f}",
                    'parcela_contrato': f"{p['parcela_contrato']:.2f}",
                    'total_mes': f"{p['total_mes']:.2f}"
                })
        return filename

if __name__ == "__main__":
    p1 = Property(tipo='apartamento', quartos=1, vagas=0, tem_criancas=False)
    b1 = Budget(p1, contrato_parcelas=5)

    print("Exemplo 1 - aluguel:", to_currency(b1.calcular_aluguel()))
    print("Parcela contrato (5x):", to_currency(b1.parcela_contrato()))

    parcelas_ex1 = b1.gerar_parcelas_12_meses()
    arquivo = CSVGenerator.salvar_csv(parcelas_ex1, filename='orcamento_exemplo1.csv')

    print("CSV gerado:", arquivo)

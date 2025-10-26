# Create your models here.# Em seu_app/models.py
from django.db import models

class Ano(models.Model):
    """
    Tabela Anual: Contém os dados agregados para um ano inteiro.
    Esta é a tabela "pai" de mais alto nível.
    """
    # Usamos o ano como chave primária, pois é um identificador único
    ano = models.IntegerField(
        primary_key=True, 
        verbose_name="Ano da Medição"
    )
    
    # Padronizando os nomes para 'snake_case' (ex: temperatura_maxima_ano)
    temperatura_maxima_ano = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text="Temperatura máxima registrada no ano (°C)"
    )
    temperatura_minima_ano = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text="Temperatura mínima registrada no ano (°C)"
    )
    precipitacao_total_ano = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        help_text="Precipitação (chuva) acumulada no ano (mm)"
    )
    radiacao_solar_total_ano = models.FloatField(
        null=True, blank=True,
        help_text="Radiação solar acumulada no ano (MJ/m²)"
    )
    maior_rajada_vento_ano = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        help_text="Maior rajada de vento registrada no ano (m/s)"
    )
    direcao_maior_rajada_ano = models.IntegerField(
        null=True, blank=True,
        help_text="Direção da maior rajada de vento (em graus)"
    )
    media_anual_temp_maximas = models.FloatField(
        null=True, blank=True,
        help_text="Média das temperaturas máximas diárias do ano"
    )
    temperatura_media_anual = models.FloatField(
        null=True, blank=True,
        help_text="Temperatura média do ano"
    )
    vento_media_anual = models.FloatField(
        null=True, blank=True,
        help_text="Velocidade média do vento no ano"
    )
    meses_com_dados = models.IntegerField(
        null=True, blank=True,
        help_text="Contagem de meses com dados válidos"
    )

    class Meta:
        verbose_name = "Registro Anual"
        verbose_name_plural = "Registros Anuais"
        ordering = ['-ano'] # Ordena do mais recente para o mais antigo

    def __str__(self):
        # Isso ajuda a identificar o objeto no Admin do Django
        return f"Dados Anuais de {self.ano}"


class Mes(models.Model):
    """
    Tabela Mensal: Contém os dados agregados para um mês específico,
    relacionado a um Ano.
    """
    # RELACIONAMENTO: Um 'Ano' pode ter vários 'Meses'
    ano = models.ForeignKey(
        Ano, 
        on_delete=models.CASCADE, 
        related_name="meses",
        verbose_name="Ano"
    )
    
    # O número do mês (1 para Jan, 12 para Dez)
    mes = models.IntegerField(
        verbose_name="Mês"
    )
    
    temperatura_maxima_mes = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    media_temp_maximas = models.FloatField(null=True, blank=True)
    temperatura_minima_mes = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temperatura_media_mes = models.FloatField(null=True, blank=True)
    umidade_maxima_mes = models.IntegerField(null=True, blank=True)
    umidade_minima_mes = models.IntegerField(null=True, blank=True)
    umidade_media_mes = models.FloatField(null=True, blank=True)
    precipitacao_total_mes = models.FloatField(null=True, blank=True)
    radiacao_solar_total_mes = models.FloatField(null=True, blank=True)
    vento_media_mes = models.FloatField(null=True, blank=True)
    maior_rajada_vento_mes = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    direcao_maior_rajada = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "Registro Mensal"
        verbose_name_plural = "Registros Mensais"
        # Garante que não exista "Janeiro de 2024" duas vezes
        unique_together = ('ano', 'mes')
        ordering = ['-ano', '-mes']

    def __str__(self):
        return f"Dados de {self.mes}/{self.ano}"


class Dia(models.Model):
    """
    Tabela Diária: Contém os dados agregados para um dia específico,
    relacionado a um Mês.
    """
    # RELACIONAMENTO: Um 'Mes' pode ter vários 'Dias'
    mes = models.ForeignKey(
        Mes, 
        on_delete=models.CASCADE, 
        related_name="dias",
        verbose_name="Mês"
    )
    
    # Campo de data, que deve ser único para este registro
    data_medicao = models.DateField(
        unique=True,
        verbose_name="Data da Medição"
    )
    
    temp_maxima = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temp_minima = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temp_media = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    umidade_minima = models.IntegerField(null=True, blank=True)
    umidade_media = models.FloatField(null=True, blank=True)
    chuva = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, help_text="Precipitação (mm)")
    vento_velocidade_media = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="m/s")
    
    # Nomes dos campos corrigidos e padronizados
    umidade_maxima = models.IntegerField(null=True, blank=True) # "maiorUmidade"
    radiacao_solar = models.FloatField(null=True, blank=True) # "radiacaoSolar"
    rajada_de_vento = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True) # "rajadaDeVento"
    direcao_rajada = models.IntegerField(null=True, blank=True) # "direcaoRajada"

    class Meta:
        verbose_name = "Registro Diário"
        verbose_name_plural = "Registros Diários"
        ordering = ['-data_medicao']

    def __str__(self):
        return f"Dados de {self.data_medicao}"


class Hora(models.Model):
    """
    Tabela Horária: Contém os dados brutos de uma hora específica,
    relacionada a um Dia.
    """
    # RELACIONAMENTO: Um 'Dia' pode ter várias 'Horas'
    dia = models.ForeignKey(
        Dia, 
        on_delete=models.CASCADE, 
        related_name="horarios",
        verbose_name="Dia"
    )
    
    hora_medicao = models.TimeField(verbose_name="Hora da Medição")
    
    temp_minima = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    temp_maxima = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    umidade_maxima = models.IntegerField(null=True, blank=True)
    umidade_minima = models.IntegerField(null=True, blank=True)
    chuva = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Precipitação (mm)")
    radiacao_global = models.FloatField(null=True, blank=True, help_text="MJ/m²")
    vento_velocidade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="m/s")
    vento_rajada = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="m/s")
    vento_direcao = models.IntegerField(null=True, blank=True, help_text="em graus")

    class Meta:
        verbose_name = "Registro por Hora"
        verbose_name_plural = "Registros por Hora"
        # Garante que não exista "21:00" duas vezes para o mesmo dia
        unique_together = ('dia', 'hora_medicao')
        ordering = ['-dia', '-hora_medicao']

    def __str__(self):
        return f"{self.dia} - {self.hora_medicao}"

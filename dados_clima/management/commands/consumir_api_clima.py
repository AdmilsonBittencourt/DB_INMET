# Em dados_clima/management/commands/consumir_api_clima.py

from django.core.management.base import BaseCommand, CommandError

# 1. IMPORTA O SEU NOVO SERVIÇO
from dados_clima.services import processar_e_salvar_dados_diarios

class Command(BaseCommand):
    help = 'Consome a API externa e salva os dados climáticos diários.'

    # 2. Adiciona um argumento para podermos passar a data
    def add_arguments(self, parser):
        parser.add_argument(
            'data', 
            type=str, 
            help='A data para buscar os dados (formato: YYYY-MM-DD)'
        )

    # 3. O handle agora só chama o serviço
    def handle(self, *args, **options):
        
        data_para_buscar = options['data']
        
        self.stdout.write(self.style.NOTICE(
            f"Iniciando processo para a data: {data_para_buscar}"
        ))

        try:
            # 4. CHAMA O CÉREBRO (A LÓGICA DE NEGÓCIO)
            processar_e_salvar_dados_diarios(data_str=data_para_buscar)
            
            self.stdout.write(self.style.SUCCESS(
                f"Processo finalizado com sucesso para {data_para_buscar}."
            ))
            
        except Exception as e:
            # Pega qualquer erro inesperado que o service não pegou
            self.stderr.write(self.style.ERROR(f"Erro fatal: {e}"))
            raise CommandError(f"Falha no processamento de {data_para_buscar}.")
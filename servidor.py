"""
Servidor local StudyGames (Flask)
- Serve o portal index.html na raiz (http://localhost:5000)
- Recebe e grava eventos de telemetria em telemetria_studygames.csv (compatível com Excel/Jamovi)
- Persiste atividades criadas na aba Professor em atividades_customizadas.json
"""

from flask import Flask, request, send_from_directory, jsonify
import csv
import json
import os
from datetime import datetime

app = Flask(__name__)

ARQUIVO_CSV = 'telemetria_studygames.csv'
ARQUIVO_ATIVIDADES = 'atividades_customizadas.json'


def inicializar_csv():
    """Cria a planilha de telemetria com cabeçalho caso ainda não exista."""
    if not os.path.exists(ARQUIVO_CSV):
        with open(ARQUIVO_CSV, mode='w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow([
                'Data_Hora',
                'ID_Participante',
                'Tipo_Evento',
                'Modalidade_Jogo',
                'Nivel',
                'Item_ou_Pergunta',
                'Acertou',
                'Qtd_Erros',
                'Tempo_Segundos',
                'Alto_Contraste',
                'Fonte_Ampliada',
                'Modo_Dislexia',
                'Tempo_Oculto'
            ])


@app.route('/')
def index():
    """Serve o arquivo principal index.html na raiz do projeto."""
    return send_from_directory('.', 'index.html')


@app.route('/api/status', methods=['GET'])
def status():
    """Endpoint de verificação de saúde usado pela pílula 'Servidor Conectado'."""
    return jsonify({"status": "online"}), 200


@app.route('/api/telemetria', methods=['POST'])
def receber_telemetria():
    """Recebe cada evento de resposta, conclusão ou ajuste de acessibilidade e anexa ao CSV."""
    try:
        dados = request.get_json(silent=True) or {}
        inicializar_csv()

        with open(ARQUIVO_CSV, mode='a', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow([
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                dados.get('participante', 'Anonimo'),
                dados.get('tipo_evento', 'resposta_item'),
                dados.get('jogo', ''),
                dados.get('nivel', ''),
                dados.get('item', ''),
                dados.get('acertou', ''),
                dados.get('erros', 0),
                dados.get('tempo_segundos', 0),
                dados.get('alto_contraste', 'Inativo'),
                dados.get('fonte_ampliada', 'Inativo'),
                dados.get('modo_dislexia', 'Inativo'),
                dados.get('tempo_oculto', 'Inativo')
            ])
        return jsonify({"status": "registrado"}), 200
    except Exception as e:
        return jsonify({"status": "erro", "detalhe": str(e)}), 500


@app.route('/api/atividades', methods=['POST'])
def salvar_atividade():
    """Armazena novas atividades adicionadas pelo painel do Professor em JSON local."""
    try:
        nova_atividade = request.get_json(silent=True) or {}
        atividades = []

        if os.path.exists(ARQUIVO_ATIVIDADES):
            with open(ARQUIVO_ATIVIDADES, mode='r', encoding='utf-8') as f:
                atividades = json.load(f)

        atividades.append({
            'criado_em': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            **nova_atividade
        })

        with open(ARQUIVO_ATIVIDADES, mode='w', encoding='utf-8') as f:
            json.dump(atividades, f, ensure_ascii=False, indent=2)

        return jsonify({"status": "salvo"}), 200
    except Exception as e:
        return jsonify({"status": "erro", "detalhe": str(e)}), 500


if __name__ == '__main__':
    inicializar_csv()
    print("=========================================")
    print("Servidor StudyGames rodando!")
    print("Acesse no seu PC: http://localhost:5000")
    print("=========================================")
    app.run(host='0.0.0.0', port=5000, debug=True)
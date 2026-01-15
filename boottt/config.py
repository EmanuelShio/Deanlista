# config.py - Arquivo de configuração do bot

# ========================================
# TOKEN DO BOT
# ========================================
# Obtenha seu token em: https://t.me/BotFather
BOT_TOKEN = "8318442308:AAE4leCI5pIA6A3LY5bhNXdfCIptYrhgJTk"

# ========================================
# ADMINISTRADORES
# ========================================
# IDs dos usuários administradores
# Para descobrir seu ID, use @userinfobot no Telegram
ADMIN_IDS = [
    8582870554,  # Substitua pelo seu ID
    # Adicione mais IDs conforme necessário
]

# ========================================
# CONFIGURAÇÕES DE GRUPOS
# ========================================
# Número mínimo de membros/inscritos
MIN_MEMBERS = 10

# Número máximo de grupos por usuário
MAX_GROUPS_PER_USER = 1

# ========================================
# CONFIGURAÇÕES DE ENVIO AUTOMÁTICO
# ========================================
# Intervalo entre envios (em segundos)
# 3600 = 1 hora
BROADCAST_INTERVAL = 3600

# Horários específicos para envio (formato 24h)
# None = desabilitado
# Exemplo: ["09:00", "15:00", "21:00"]
SCHEDULED_TIMES = None

# ========================================
# CONFIGURAÇÕES DE MENSAGENS
# ========================================
# Mensagem de boas-vindas personalizada
CUSTOM_WELCOME = """
🎉 Bem-vindo ao nosso Bot de Divulgação!

Aqui você pode promover seus grupos e canais gratuitamente!
"""

# Footer para as listas
LIST_FOOTER = """
━━━━━━━━━━━━━━━━
🤖 Bot de Divulgação
📢 Cadastre seu grupo: /adicionar
"""

# ========================================
# CONFIGURAÇÕES DE RANKING
# ========================================
# Número de grupos exibidos no ranking
RANKING_SIZE = 20

# Atualizar membros automaticamente
AUTO_UPDATE_MEMBERS = True

# ========================================
# CONFIGURAÇÕES DE SEGURANÇA
# ========================================
# Verificar se links são válidos
VALIDATE_LINKS = True

# Palavras proibidas nas descrições
BLOCKED_WORDS = [
    "spam",
    "scam",
    # Adicione mais palavras conforme necessário
]

# ========================================
# CONFIGURAÇÕES DE LOGS
# ========================================
# Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL = "INFO"

# Arquivo de log
LOG_FILE = "bot.log"

# ========================================
# CONFIGURAÇÕES DE BANCO DE DADOS
# ========================================
DATABASE_FILE = "bot_database.db"

# Backup automático do banco
AUTO_BACKUP = True
BACKUP_INTERVAL = 86400  # 24 horas em segundos

# ========================================
# RECURSOS EXTRAS
# ========================================
# Habilitar sistema de pontos
ENABLE_POINTS = True

# Habilitar notificações para proprietários
NOTIFY_OWNERS = True

# Habilitar estatísticas detalhadas
DETAILED_STATS = True

# ========================================
# MENSAGENS PERSONALIZADAS
# ========================================
MESSAGES = {
    'group_approved': "✅ Seu grupo **{name}** foi aprovado e já está na lista!",
    'group_rejected': "❌ Seu grupo **{name}** foi rejeitado.\nMotivo: {reason}",
    'not_enough_members': "❌ Seu grupo precisa ter no mínimo {min} membros!",
    'max_groups_reached': "❌ Você atingiu o limite de {max} grupos cadastrados!",
    'invalid_link': "❌ O link fornecido é inválido!",
    'group_removed': "✅ Grupo removido com sucesso!",
}

# ========================================
# CONFIGURAÇÕES AVANÇADAS
# ========================================
# Timeout para requisições (segundos)
REQUEST_TIMEOUT = 30

# Delay entre mensagens para evitar rate limit (segundos)
MESSAGE_DELAY = 1

# Retry automático em caso de falha
AUTO_RETRY = True
MAX_RETRIES = 3

print("✅ Configurações carregadas com sucesso!")
print(f"📊 Mínimo de membros: {MIN_MEMBERS}")
print(f"👥 Admins configurados: {len(ADMIN_IDS)}")
print(f"⏰ Intervalo de broadcast: {BROADCAST_INTERVAL}s")
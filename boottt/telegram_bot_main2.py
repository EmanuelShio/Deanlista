import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from datetime import time
import asyncio
from database import Database
from config import BOT_TOKEN, ADMIN_IDS, MIN_MEMBERS
from admin_commands import (
    approve_command, reject_command, stats_command,
    broadcast_command, remove_group_admin, ban_user_command,
    unban_user_command, list_all_groups_command, update_members_command
)
from user_commands import remove_group_command

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Inicializar banco de dados
db = Database()

class TelegramListBot:
    def __init__(self):
        self.app = Application.builder().token(BOT_TOKEN).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Configura todos os handlers do bot"""
        # Comandos básicos
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("ajuda", self.help_command))
        self.app.add_handler(CommandHandler("menu", self.menu_command))
        
        # Comandos de usuário
        self.app.add_handler(CommandHandler("adicionar", self.add_group_command))
        self.app.add_handler(CommandHandler("meusgrupos", self.my_groups_command))
        self.app.add_handler(CommandHandler("remover", remove_group_command))
        self.app.add_handler(CommandHandler("ranking", self.ranking_command))
        self.app.add_handler(CommandHandler("lista", self.list_command))
        
        # Comandos admin
        self.app.add_handler(CommandHandler("admin", self.admin_panel))
        self.app.add_handler(CommandHandler("broadcast", broadcast_command))
        self.app.add_handler(CommandHandler("stats", stats_command))
        self.app.add_handler(CommandHandler("aprovar", approve_command))
        self.app.add_handler(CommandHandler("rejeitar", reject_command))
        self.app.add_handler(CommandHandler("removergrupo", remove_group_admin))
        self.app.add_handler(CommandHandler("banir", ban_user_command))
        self.app.add_handler(CommandHandler("desbanir", unban_user_command))
        self.app.add_handler(CommandHandler("todosgrupos", list_all_groups_command))
        self.app.add_handler(CommandHandler("atualizarmembros", update_members_command))
        
        # Callback handlers
        self.app.add_handler(CallbackQueryHandler(self.button_handler))
        
        # Handler para mensagens de texto
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando /start"""
        user = update.effective_user
        db.add_user(user.id, user.username, user.first_name)
        
        welcome_text = f"""
🤖 **Bem-vindo ao Bot de Divulgação, {user.first_name}!**

📢 Este bot permite que você:
✅ Cadastre seus grupos/canais
✅ Receba listas de divulgação automaticamente
✅ Acompanhe seu ranking de popularidade
✅ Cresça sua comunidade gratuitamente!

⚙️ **Como funciona:**
1. **Promoção Automática:** A cada hora, compartilhamos listas de canais e grupos participantes.
2. **Crescimento Conjunto:** Quanto mais membros, maior sua posição no ranking!

⚡ **Requisitos:**
• Mínimo de {MIN_MEMBERS} membros/inscritos
• Manter as regras da plataforma
• Lista mantida atualizada

Use /menu para começar ou /ajuda para ver todos os comandos!
"""
        
        keyboard = [
            [InlineKeyboardButton("📋 Menu Principal", callback_data="menu")],
            [InlineKeyboardButton("➕ Adicionar Grupo/Canal", callback_data="add_group")],
            [InlineKeyboardButton("📊 Ver Ranking", callback_data="ranking")],
            [InlineKeyboardButton("❓ Ajuda", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Menu principal"""
        keyboard = [
            [InlineKeyboardButton("➕ Adicionar Grupo/Canal", callback_data="add_group")],
            [InlineKeyboardButton("📋 Meus Grupos", callback_data="my_groups")],
            [InlineKeyboardButton("📊 Ranking", callback_data="ranking")],
            [InlineKeyboardButton("📜 Ver Lista Atual", callback_data="current_list")],
            [InlineKeyboardButton("❓ Ajuda", callback_data="help")]
        ]
        
        if update.effective_user.id in ADMIN_IDS:
            keyboard.append([InlineKeyboardButton("👨‍💼 Painel Admin", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = "🏠 **Menu Principal**\n\nEscolha uma opção abaixo:"
        
        if update.message:
            await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        else:
            await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando de ajuda"""
        help_text = """
📚 **Lista de Comandos:**

**👤 Comandos de Usuário:**
/start - Iniciar o bot
/menu - Menu principal
/adicionar - Adicionar grupo/canal
/meusgrupos - Ver seus grupos cadastrados
/remover <id> - Remover um grupo
/ranking - Ver ranking de popularidade
/lista - Ver lista atual de grupos
/ajuda - Mostrar esta mensagem

**📝 Como adicionar um grupo/canal:**
1. Use o comando /adicionar
2. Envie o link do grupo/canal
3. Envie o nome para exibição
4. Envie uma descrição breve
5. Aguarde aprovação

**⚠️ Regras:**
• Mínimo de {MIN_MEMBERS} membros/inscritos
• Proibido conteúdo ilegal
• Links devem estar funcionando
• Descumprimento resulta em banimento permanente

**📊 Sistema de Ranking:**
Quanto mais membros seu grupo tiver, melhor sua posição no ranking!
"""
        
        if update.message:
            await update.message.reply_text(help_text, parse_mode='Markdown')
        else:
            await update.callback_query.message.edit_text(help_text, parse_mode='Markdown')
    
    async def add_group_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Iniciar processo de adicionar grupo"""
        context.user_data['awaiting'] = 'group_link'
        
        await update.message.reply_text(
            "➕ **Adicionar Grupo/Canal**\n\n"
            "📎 Envie o link do seu grupo ou canal:\n"
            "Exemplo: https://t.me/seugrupo ou @seucanal\n\n"
            "❌ Envie /cancelar para cancelar.",
            parse_mode='Markdown'
        )
    
    async def my_groups_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Mostrar grupos do usuário"""
        user_id = update.effective_user.id
        groups = db.get_user_groups(user_id)
        
        if not groups:
            message_text = (
                "❌ Você ainda não tem grupos cadastrados.\n\n"
                "Use /adicionar para cadastrar seu primeiro grupo!"
            )
            if update.message:
                await update.message.reply_text(message_text)
            else:
                await update.callback_query.message.reply_text(message_text)
            return
        
        text = "📋 **Seus Grupos Cadastrados:**\n\n"
        
        for group in groups:
            status_emoji = "✅" if group['status'] == 'approved' else "⏳" if group['status'] == 'pending' else "❌"
            text += f"{status_emoji} **{group['name']}**\n"
            text += f"   🔗 Link: {group['link']}\n"
            text += f"   👥 Membros: {group['members']}\n"
            text += f"   📊 Status: {group['status']}\n"
            text += f"   🆔 ID: `{group['id']}`\n\n"
        
        text += "\n💡 Para remover um grupo, use: /remover <ID>"
        
        if update.message:
            await update.message.reply_text(text, parse_mode='Markdown')
        else:
            await update.callback_query.message.reply_text(text, parse_mode='Markdown')
    
    async def ranking_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Mostrar ranking"""
        groups = db.get_ranking()
        
        if not groups:
            await update.message.reply_text("📊 Ainda não há grupos no ranking!")
            return
        
        text = "🏆 **Ranking de Popularidade**\n\n"
        
        medals = ["🥇", "🥈", "🥉"]
        
        for i, group in enumerate(groups[:20], 1):
            medal = medals[i-1] if i <= 3 else f"{i}."
            text += f"{medal} **{group['name']}**\n"
            text += f"   👥 {group['members']} membros\n"
            text += f"   🔗 {group['link']}\n\n"
        
        keyboard = [[InlineKeyboardButton("🔄 Atualizar", callback_data="ranking")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if update.message:
            await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        else:
            await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enviar lista atual"""
        await self.send_list(update.effective_chat.id, context)
    
    async def admin_panel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Painel administrativo"""
        if update.effective_user.id not in ADMIN_IDS:
            await update.message.reply_text("❌ Você não tem permissão para acessar o painel admin!")
            return
        
        keyboard = [
            [InlineKeyboardButton("✅ Aprovar Pendentes", callback_data="admin_pending")],
            [InlineKeyboardButton("📊 Estatísticas", callback_data="admin_stats")],
            [InlineKeyboardButton("📢 Enviar Broadcast", callback_data="admin_broadcast")],
            [InlineKeyboardButton("👥 Ver Todos Grupos", callback_data="admin_all_groups")],
            [InlineKeyboardButton("🔙 Voltar", callback_data="menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = "👨‍💼 **Painel Administrativo**\n\nEscolha uma opção:"
        
        if update.message:
            await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        else:
            await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler para botões inline"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "menu":
            await self.menu_command(update, context)
        elif data == "help":
            await self.help_command(update, context)
        elif data == "add_group":
            context.user_data['awaiting'] = 'group_link'
            await query.message.reply_text(
                "➕ **Adicionar Grupo/Canal**\n\n"
                "📎 Envie o link do seu grupo ou canal:",
                parse_mode='Markdown'
            )
        elif data == "ranking":
            await self.ranking_command(update, context)
        elif data == "admin_panel":
            await self.admin_panel(update, context)
        elif data == "current_list":
            await self.send_list(query.message.chat_id, context)
        elif data == "my_groups":
            await self.my_groups_command(update, context)
        elif data == "admin_pending":
            pending = db.get_pending_groups()
            if not pending:
                await query.message.reply_text("✅ Nenhum grupo pendente!")
            else:
                text = "⏳ **Grupos Pendentes:**\n\n"
                for group in pending[:10]:
                    text += f"🆔 {group['id']} - **{group['name']}**\n"
                    text += f"   👥 {group['members']} membros\n"
                    text += f"   👤 Owner: {group['owner_id']}\n\n"
                await query.message.reply_text(text, parse_mode='Markdown')
        elif data == "admin_stats":
            await stats_command(update, context)
        elif data == "admin_broadcast":
            await query.message.reply_text(
                "📢 **Enviar Broadcast**\n\n"
                "Use: /broadcast <sua mensagem>",
                parse_mode='Markdown'
            )
        elif data == "admin_all_groups":
            await list_all_groups_command(update, context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handler para mensagens de texto"""
        if 'awaiting' not in context.user_data:
            return
        
        awaiting = context.user_data['awaiting']
        
        if awaiting == 'group_link':
            context.user_data['group_link'] = update.message.text
            context.user_data['awaiting'] = 'group_name'
            await update.message.reply_text(
                "✏️ Agora envie o **nome** do grupo/canal:",
                parse_mode='Markdown'
            )
        
        elif awaiting == 'group_name':
            context.user_data['group_name'] = update.message.text
            context.user_data['awaiting'] = 'group_description'
            await update.message.reply_text(
                "📝 Envie uma **descrição breve** do grupo/canal:",
                parse_mode='Markdown'
            )
        
        elif awaiting == 'group_description':
            context.user_data['group_description'] = update.message.text
            context.user_data['awaiting'] = 'group_members'
            await update.message.reply_text(
                f"👥 Quantos **membros/inscritos** tem seu grupo?\n(Mínimo: {MIN_MEMBERS})",
                parse_mode='Markdown'
            )
        
        elif awaiting == 'group_members':
            try:
                members = int(update.message.text)
                
                if members < MIN_MEMBERS:
                    await update.message.reply_text(
                        f"❌ Seu grupo precisa ter no mínimo {MIN_MEMBERS} membros!\n\n"
                        "Volte quando atingir esse número. 😊"
                    )
                    context.user_data.clear()
                    return
                
                # Salvar dados antes de limpar
                group_link = context.user_data['group_link']
                group_name = context.user_data['group_name']
                group_description = context.user_data['group_description']
                
                # Salvar grupo no banco
                group_id = db.add_group(
                    owner_id=update.effective_user.id,
                    link=group_link,
                    name=group_name,
                    description=group_description,
                    members=members
                )
                
                context.user_data.clear()
                
                await update.message.reply_text(
                    "✅ **Grupo cadastrado com sucesso!**\n\n"
                    f"🆔 ID do grupo: `{group_id}`\n"
                    "⏳ Status: Aguardando aprovação\n\n"
                    "📢 Você será notificado quando seu grupo for aprovado!",
                    parse_mode='Markdown'
                )
                
                # Notificar admins
                for admin_id in ADMIN_IDS:
                    try:
                        await context.bot.send_message(
                            admin_id,
                            f"🆕 **Novo grupo para aprovação!**\n\n"
                            f"👤 Usuário: {update.effective_user.first_name}\n"
                            f"📝 Nome: {group_name}\n"
                            f"👥 Membros: {members}\n"
                            f"🆔 ID: {group_id}\n\n"
                            f"Use /aprovar {group_id} ou /rejeitar {group_id}",
                            parse_mode='Markdown'
                        )
                    except:
                        pass
                
            except ValueError:
                await update.message.reply_text("❌ Por favor, envie apenas números!")
    
    async def send_list(self, chat_id, context: ContextTypes.DEFAULT_TYPE):
        """Enviar lista de grupos"""
        groups = db.get_approved_groups()
        
        if not groups:
            await context.bot.send_message(chat_id, "📋 Ainda não há grupos aprovados na lista!")
            return
        
        text = "📢 **Lista de Grupos e Canais para Divulgação**\n\n"
        
        for i, group in enumerate(groups[:30], 1):
            text += f"{i}. **{group['name']}**\n"
            text += f"   📝 {group['description']}\n"
            text += f"   👥 {group['members']} membros\n"
            text += f"   🔗 {group['link']}\n\n"
        
        text += "\n💡 Use /adicionar para incluir seu grupo na próxima lista!"
        
        await context.bot.send_message(chat_id, text, parse_mode='Markdown', disable_web_page_preview=True)
    
    async def broadcast_lists(self, context: ContextTypes.DEFAULT_TYPE):
        """Enviar lista para todos os grupos cadastrados"""
        groups = db.get_all_group_chats()
        
        for group in groups:
            try:
                await self.send_list(group['chat_id'], context)
                await asyncio.sleep(1)  # Evitar rate limit
            except Exception as e:
                logger.error(f"Erro ao enviar para {group['chat_id']}: {e}")
    
    def run(self):
        """Iniciar o bot"""
        # Agendar envio automático de listas (a cada hora)
        self.app.job_queue.run_repeating(self.broadcast_lists, interval=3600, first=10)
        
        logger.info("🤖 Bot iniciado com sucesso!")
        self.app.run_polling()

if __name__ == '__main__':
    bot = TelegramListBot()
    bot.run()
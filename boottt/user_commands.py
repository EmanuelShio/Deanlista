# user_commands.py - Comandos extras para usuários

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import Database
from config import MIN_MEMBERS

db = Database()

async def remove_group_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Remover grupo do usuário"""
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /remover <ID_DO_GRUPO>\n\n"
            "💡 Use /meusgrupos para ver os IDs dos seus grupos"
        )
        return
    
    try:
        group_id = int(context.args[0])
        user_id = update.effective_user.id
        
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        if group['owner_id'] != user_id:
            await update.message.reply_text("❌ Você não é o proprietário deste grupo!")
            return
        
        db.remove_group(group_id)
        
        await update.message.reply_text(
            f"✅ Grupo **{group['name']}** removido com sucesso!",
            parse_mode='Markdown'
        )
        
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def edit_group_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Editar informações do grupo"""
    if not context.args:
        await update.message.reply_text(
            "✏️ **Editar Grupo**\n\n"
            "Use: /editar <ID_DO_GRUPO>\n"
            "Exemplo: /editar 123"
        )
        return
    
    try:
        group_id = int(context.args[0])
        user_id = update.effective_user.id
        
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        if group['owner_id'] != user_id:
            await update.message.reply_text("❌ Você não é o proprietário deste grupo!")
            return
        
        keyboard = [
            [InlineKeyboardButton("📝 Editar Nome", callback_data=f"edit_name_{group_id}")],
            [InlineKeyboardButton("📋 Editar Descrição", callback_data=f"edit_desc_{group_id}")],
            [InlineKeyboardButton("👥 Atualizar Membros", callback_data=f"edit_members_{group_id}")],
            [InlineKeyboardButton("🔗 Editar Link", callback_data=f"edit_link_{group_id}")],
            [InlineKeyboardButton("❌ Cancelar", callback_data="menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = f"✏️ **Editar Grupo**\n\n"
        text += f"📝 Nome: {group['name']}\n"
        text += f"📋 Descrição: {group['description']}\n"
        text += f"👥 Membros: {group['members']}\n"
        text += f"🔗 Link: {group['link']}\n\n"
        text += "Escolha o que deseja editar:"
        
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
        
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def search_groups_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Buscar grupos por palavra-chave"""
    if not context.args:
        await update.message.reply_text(
            "🔍 **Buscar Grupos**\n\n"
            "Use: /buscar <palavra-chave>\n"
            "Exemplo: /buscar tecnologia"
        )
        return
    
    keyword = " ".join(context.args).lower()
    all_groups = db.get_approved_groups()
    
    # Filtrar grupos que contém a palavra-chave
    results = [
        g for g in all_groups 
        if keyword in g['name'].lower() or keyword in g['description'].lower()
    ]
    
    if not results:
        await update.message.reply_text(
            f"❌ Nenhum grupo encontrado com '{keyword}'\n\n"
            "💡 Tente outras palavras-chave!"
        )
        return
    
    text = f"🔍 **Resultados para '{keyword}':**\n\n"
    
    for i, group in enumerate(results[:10], 1):
        text += f"{i}. **{group['name']}**\n"
        text += f"   📝 {group['description']}\n"
        text += f"   👥 {group['members']} membros\n"
        text += f"   🔗 {group['link']}\n\n"
    
    if len(results) > 10:
        text += f"\n... e mais {len(results) - 10} resultados"
    
    await update.message.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)

async def top_groups_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostrar top 10 grupos"""
    groups = db.get_ranking(limit=10)
    
    if not groups:
        await update.message.reply_text("📊 Ainda não há grupos no ranking!")
        return
    
    text = "⭐ **Top 10 Grupos Mais Populares**\n\n"
    
    medals = ["🥇", "🥈", "🥉"]
    
    for i, group in enumerate(groups, 1):
        medal = medals[i-1] if i <= 3 else f"{i}."
        text += f"{medal} **{group['name']}**\n"
        text += f"   👥 {group['members']:,} membros\n"
        text += f"   🔗 {group['link']}\n"
        text += f"   📝 {group['description'][:50]}...\n\n"
    
    keyboard = [[InlineKeyboardButton("🔄 Ver Ranking Completo", callback_data="ranking")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        text, 
        reply_markup=reply_markup, 
        parse_mode='Markdown',
        disable_web_page_preview=True
    )

async def my_stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostrar estatísticas do usuário"""
    user_id = update.effective_user.id
    groups = db.get_user_groups(user_id)
    
    if not groups:
        await update.message.reply_text(
            "❌ Você ainda não tem grupos cadastrados!\n\n"
            "Use /adicionar para começar."
        )
        return
    
    total_members = sum(g['members'] for g in groups if g['status'] == 'approved')
    approved = len([g for g in groups if g['status'] == 'approved'])
    pending = len([g for g in groups if g['status'] == 'pending'])
    rejected = len([g for g in groups if g['status'] == 'rejected'])
    
    text = "📊 **Suas Estatísticas**\n\n"
    text += f"👤 Usuário: {update.effective_user.first_name}\n"
    text += f"🆔 ID: `{user_id}`\n\n"
    
    text += f"📋 **Grupos:**\n"
    text += f"✅ Aprovados: {approved}\n"
    text += f"⏳ Pendentes: {pending}\n"
    text += f"❌ Rejeitados: {rejected}\n"
    text += f"📊 Total: {len(groups)}\n\n"
    
    text += f"👥 **Alcance Total:**\n"
    text += f"📈 {total_members:,} membros\n\n"
    
    if approved > 0:
        avg_members = total_members // approved
        text += f"📊 Média: {avg_members:,} membros por grupo\n"
    
    # Grupo mais popular
    if groups:
        top_group = max(groups, key=lambda x: x['members'])
        text += f"\n🏆 **Seu Grupo Mais Popular:**\n"
        text += f"📝 {top_group['name']}\n"
        text += f"👥 {top_group['members']:,} membros\n"
    
    keyboard = [
        [InlineKeyboardButton("📋 Ver Meus Grupos", callback_data="my_groups")],
        [InlineKeyboardButton("➕ Adicionar Novo", callback_data="add_group")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def categories_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostrar grupos por categoria"""
    # Esta é uma funcionalidade futura - pode ser expandida
    text = "📂 **Categorias Disponíveis:**\n\n"
    text += "🎮 Jogos\n"
    text += "💼 Negócios\n"
    text += "🎓 Educação\n"
    text += "🎬 Entretenimento\n"
    text += "💻 Tecnologia\n"
    text += "🎨 Arte e Design\n"
    text += "🎵 Música\n"
    text += "⚽ Esportes\n\n"
    text += "🔜 Em breve! Esta funcionalidade está sendo desenvolvida."
    
    await update.message.reply_text(text)

async def invite_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gerar link de convite do bot"""
    bot_username = context.bot.username
    
    text = "🤖 **Convide Amigos para o Bot!**\n\n"
    text += f"🔗 Link de convite:\n"
    text += f"https://t.me/{bot_username}?start=invite_{update.effective_user.id}\n\n"
    text += "📢 Compartilhe este link e ajude mais pessoas a divulgarem seus grupos!"
    
    keyboard = [[InlineKeyboardButton("📤 Compartilhar", url=f"https://t.me/share/url?url=https://t.me/{bot_username}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def rules_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostrar regras do bot"""
    text = "📜 **Regras do Bot de Divulgação**\n\n"
    
    text += "✅ **Permitido:**\n"
    text += f"• Grupos com no mínimo {MIN_MEMBERS} membros\n"
    text += "• Canais públicos ou privados\n"
    text += "• Conteúdo legal e apropriado\n"
    text += "• Grupos de qualquer categoria\n\n"
    
    text += "❌ **Proibido:**\n"
    text += "• Conteúdo ilegal\n"
    text += "• Pornografia ou conteúdo adulto\n"
    text += "• Golpes e fraudes\n"
    text += "• Spam excessivo\n"
    text += "• Links falsos ou quebrados\n"
    text += "• Violação de direitos autorais\n\n"
    
    text += "⚠️ **Consequências:**\n"
    text += "• 1ª violação: Aviso\n"
    text += "• 2ª violação: Remoção do grupo\n"
    text += "• 3ª violação: Banimento permanente\n\n"
    
    text += "📝 **Dicas:**\n"
    text += "• Mantenha informações atualizadas\n"
    text += "• Use descrições claras\n"
    text += "• Atualize o número de membros regularmente\n"
    text += "• Seja ativo na comunidade\n\n"
    
    text += "💡 Ao usar este bot, você concorda com estas regras."
    
    keyboard = [[InlineKeyboardButton("✅ Entendi", callback_data="menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def feedback_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enviar feedback para os admins"""
    if not context.args:
        await update.message.reply_text(
            "💬 **Enviar Feedback**\n\n"
            "Use: /feedback <sua mensagem>\n"
            "Exemplo: /feedback O bot está ótimo!"
        )
        return
    
    feedback_text = " ".join(context.args)
    user = update.effective_user
    
    # Enviar para admins
    from config import ADMIN_IDS
    
    admin_message = f"💬 **Novo Feedback**\n\n"
    admin_message += f"👤 De: {user.first_name} ({user.id})\n"
    admin_message += f"📝 Mensagem: {feedback_text}"
    
    sent = 0
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(admin_id, admin_message, parse_mode='Markdown')
            sent += 1
        except:
            pass
    
    if sent > 0:
        await update.message.reply_text(
            "✅ Feedback enviado com sucesso!\n\n"
            "📬 Os administradores receberão sua mensagem."
        )
    else:
        await update.message.reply_text(
            "❌ Erro ao enviar feedback. Tente novamente mais tarde."
        )
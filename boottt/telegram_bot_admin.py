# admin_commands.py - Comandos administrativos adicionais

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import Database
from config import ADMIN_IDS
import asyncio

db = Database()

async def check_admin(update: Update) -> bool:
    """Verificar se usuário é admin"""
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando!")
        return False
    return True

async def approve_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Aprovar um grupo pendente"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /aprovar <ID_DO_GRUPO>\n"
            "Exemplo: /aprovar 123"
        )
        return
    
    try:
        group_id = int(context.args[0])
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        if group['status'] == 'approved':
            await update.message.reply_text("⚠️ Este grupo já está aprovado!")
            return
        
        db.approve_group(group_id)
        
        await update.message.reply_text(
            f"✅ Grupo **{group['name']}** aprovado com sucesso!\n\n"
            f"👤 Proprietário: {group['owner_id']}\n"
            f"👥 Membros: {group['members']}\n"
            f"🔗 Link: {group['link']}",
            parse_mode='Markdown'
        )
        
        # Notificar proprietário
        try:
            await context.bot.send_message(
                group['owner_id'],
                f"✅ **Seu grupo foi aprovado!**\n\n"
                f"📝 {group['name']}\n"
                f"🎉 Seu grupo já está aparecendo nas listas de divulgação!",
                parse_mode='Markdown'
            )
        except:
            pass
            
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def reject_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Rejeitar um grupo pendente"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /rejeitar <ID_DO_GRUPO> [motivo]\n"
            "Exemplo: /rejeitar 123 Conteúdo inadequado"
        )
        return
    
    try:
        group_id = int(context.args[0])
        reason = " ".join(context.args[1:]) if len(context.args) > 1 else "Não especificado"
        
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        db.reject_group(group_id)
        
        await update.message.reply_text(
            f"❌ Grupo **{group['name']}** rejeitado!\n\n"
            f"📝 Motivo: {reason}",
            parse_mode='Markdown'
        )
        
        # Notificar proprietário
        try:
            await context.bot.send_message(
                group['owner_id'],
                f"❌ **Seu grupo foi rejeitado**\n\n"
                f"📝 {group['name']}\n"
                f"💬 Motivo: {reason}\n\n"
                f"Você pode tentar novamente após corrigir os problemas.",
                parse_mode='Markdown'
            )
        except:
            pass
            
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostrar estatísticas do bot"""
    if not await check_admin(update):
        return
    
    stats = db.get_stats()
    pending_groups = db.get_pending_groups()
    
    text = "📊 **Estatísticas do Bot**\n\n"
    text += f"👥 Total de usuários: **{stats['total_users']}**\n"
    text += f"📋 Total de grupos: **{stats['total_groups']}**\n"
    text += f"✅ Grupos aprovados: **{stats['approved_groups']}**\n"
    text += f"⏳ Grupos pendentes: **{stats['pending_groups']}**\n"
    text += f"❌ Grupos rejeitados: **{stats['rejected_groups']}**\n\n"
    
    if pending_groups:
        text += "⏳ **Grupos aguardando aprovação:**\n\n"
        for group in pending_groups[:5]:
            text += f"🆔 {group['id']} - {group['name']}\n"
            text += f"   👥 {group['members']} membros\n"
            text += f"   👤 Owner: {group['owner_id']}\n\n"
        
        if len(pending_groups) > 5:
            text += f"... e mais {len(pending_groups) - 5} grupos\n\n"
    
    keyboard = [
        [InlineKeyboardButton("🔄 Atualizar", callback_data="admin_stats")],
        [InlineKeyboardButton("✅ Ver Pendentes", callback_data="admin_pending")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enviar mensagem para todos os usuários"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /broadcast <mensagem>\n"
            "Exemplo: /broadcast Olá a todos!"
        )
        return
    
    message = " ".join(context.args)
    users = db.get_all_users()
    
    sent = 0
    failed = 0
    
    status_msg = await update.message.reply_text(
        f"📢 Enviando broadcast para {len(users)} usuários...\n"
        f"⏳ 0/{len(users)}"
    )
    
    for i, user in enumerate(users, 1):
        try:
            await context.bot.send_message(
                user['user_id'],
                f"📢 **Mensagem da Administração:**\n\n{message}",
                parse_mode='Markdown'
            )
            sent += 1
            
            # Atualizar status a cada 10 usuários
            if i % 10 == 0:
                await status_msg.edit_text(
                    f"📢 Enviando broadcast...\n"
                    f"✅ {sent} enviadas\n"
                    f"❌ {failed} falhas\n"
                    f"⏳ {i}/{len(users)}"
                )
            
            await asyncio.sleep(0.05)  # Evitar rate limit
            
        except Exception as e:
            failed += 1
    
    db.add_broadcast(update.effective_user.id, message, sent)
    
    await status_msg.edit_text(
        f"✅ **Broadcast finalizado!**\n\n"
        f"📨 Enviadas: {sent}\n"
        f"❌ Falhas: {failed}\n"
        f"📊 Total: {len(users)}"
    )

async def remove_group_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin remover qualquer grupo"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /removergrupo <ID_DO_GRUPO>\n"
            "Exemplo: /removergrupo 123"
        )
        return
    
    try:
        group_id = int(context.args[0])
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        db.remove_group(group_id)
        
        await update.message.reply_text(
            f"✅ Grupo **{group['name']}** removido com sucesso!",
            parse_mode='Markdown'
        )
        
        # Notificar proprietário
        try:
            await context.bot.send_message(
                group['owner_id'],
                f"⚠️ Seu grupo **{group['name']}** foi removido pela administração.",
                parse_mode='Markdown'
            )
        except:
            pass
            
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def ban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Banir um usuário"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /banir <USER_ID>\n"
            "Exemplo: /banir 123456789"
        )
        return
    
    try:
        user_id = int(context.args[0])
        db.ban_user(user_id)
        
        await update.message.reply_text(f"✅ Usuário {user_id} banido com sucesso!")
        
        # Remover todos os grupos do usuário
        user_groups = db.get_user_groups(user_id)
        for group in user_groups:
            db.remove_group(group['id'])
        
        # Notificar usuário
        try:
            await context.bot.send_message(
                user_id,
                "⛔ Você foi banido do bot por violar as regras."
            )
        except:
            pass
            
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def unban_user_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Desbanir um usuário"""
    if not await check_admin(update):
        return
    
    if not context.args:
        await update.message.reply_text(
            "❌ Use: /desbanir <USER_ID>\n"
            "Exemplo: /desbanir 123456789"
        )
        return
    
    try:
        user_id = int(context.args[0])
        db.unban_user(user_id)
        
        await update.message.reply_text(f"✅ Usuário {user_id} desbanido com sucesso!")
        
        # Notificar usuário
        try:
            await context.bot.send_message(
                user_id,
                "✅ Você foi desbanido! Pode usar o bot novamente."
            )
        except:
            pass
            
    except ValueError:
        await update.message.reply_text("❌ ID inválido! Use apenas números.")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

async def list_all_groups_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Listar todos os grupos (admin)"""
    if not await check_admin(update):
        return
    
    groups = db.get_approved_groups()
    
    if not groups:
        await update.message.reply_text("📋 Nenhum grupo cadastrado ainda!")
        return
    
    text = "📋 **Todos os Grupos Cadastrados:**\n\n"
    
    for group in groups[:50]:
        status_emoji = "✅" if group['status'] == 'approved' else "⏳" if group['status'] == 'pending' else "❌"
        text += f"{status_emoji} **{group['name']}**\n"
        text += f"   🆔 ID: {group['id']}\n"
        text += f"   👥 {group['members']} membros\n"
        text += f"   👤 Owner: {group['owner_id']}\n"
        text += f"   🔗 {group['link']}\n\n"
    
    if len(groups) > 50:
        text += f"\n... e mais {len(groups) - 50} grupos"
    
    await update.message.reply_text(text, parse_mode='Markdown', disable_web_page_preview=True)

async def update_members_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Atualizar número de membros de um grupo"""
    if not await check_admin(update):
        return
    
    if len(context.args) < 2:
        await update.message.reply_text(
            "❌ Use: /atualizarmembros <ID_DO_GRUPO> <NUMERO_MEMBROS>\n"
            "Exemplo: /atualizarmembros 123 500"
        )
        return
    
    try:
        group_id = int(context.args[0])
        members = int(context.args[1])
        
        group = db.get_group_by_id(group_id)
        
        if not group:
            await update.message.reply_text("❌ Grupo não encontrado!")
            return
        
        db.update_group_members(group_id, members)
        
        await update.message.reply_text(
            f"✅ Membros do grupo **{group['name']}** atualizados!\n"
            f"📊 Antes: {group['members']}\n"
            f"📊 Agora: {members}",
            parse_mode='Markdown'
        )
        
    except ValueError:
        await update.message.reply_text("❌ IDs e números devem ser valores numéricos!")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")
#!/usr/bin/env python3
"""
Bot PeliPup para Railway - Versión optimizada para la nube
"""
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters, ContextTypes
)
from database import DatabaseManager
import schedule
import time
import threading

# Configuración de logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Estados para el ConversationHandler
(REGISTERING_ACCOUNT, REGISTERING_CLIENT, RECORDING_SALE, 
 SELECTING_PLATFORM, SELECTING_ACCOUNT, CONFIRMING_SALE) = range(6)

class PeliPupBot:
    def __init__(self, token: str, admin_chat_id: str = None):
        self.token = token
        self.admin_chat_id = admin_chat_id
        self.db = DatabaseManager()
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
        self.start_alert_scheduler()
    
    def setup_handlers(self):
        """Configura todos los handlers del bot"""
        
        # Handlers de comandos básicos
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        
        # Handler para registro de cuentas
        self.application.add_handler(ConversationHandler(
            entry_points=[CommandHandler("add_account", self.add_account_start)],
            states={
                REGISTERING_ACCOUNT: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.add_account_process)
                ]
            },
            fallbacks=[CommandHandler("cancel", self.cancel_operation)]
        ))
        
        # Handler para registro de ventas
        self.application.add_handler(ConversationHandler(
            entry_points=[CommandHandler("sell", self.sell_start)],
            states={
                REGISTERING_CLIENT: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.register_client)
                ],
                SELECTING_PLATFORM: [
                    CallbackQueryHandler(self.select_platform)
                ],
                SELECTING_ACCOUNT: [
                    CallbackQueryHandler(self.select_account)
                ],
                CONFIRMING_SALE: [
                    CallbackQueryHandler(self.confirm_sale)
                ]
            },
            fallbacks=[CommandHandler("cancel", self.cancel_operation)]
        ))
        
        # Handlers adicionales
        self.application.add_handler(CommandHandler("accounts", self.list_accounts))
        self.application.add_handler(CommandHandler("clients", self.list_clients))
        self.application.add_handler(CommandHandler("sales", self.list_sales))
        self.application.add_handler(CommandHandler("expiring", self.check_expiring))
        
        # Handler para mensajes no reconocidos
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando de inicio"""
        welcome_text = """
🎬 *Bienvenido a PeliPup Bot* 🎬

*Comandos disponibles:*
• /add_account - Agregar nueva cuenta
• /sell - Registrar venta
• /accounts - Ver cuentas disponibles
• /clients - Ver clientes
• /sales - Ver ventas
• /expiring - Ver vencimientos próximos
• /help - Ayuda

¡Gestiona tu negocio de streaming de forma fácil! 🚀
        """
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Comando de ayuda"""
        help_text = """
📋 *Guía de uso de PeliPup Bot*

*Comandos principales:*

🔹 *Registro de cuentas:*
• /add_account - Agregar nueva cuenta de streaming
• Formato: Plataforma|Email|Contraseña|Tipo de perfil

🔹 *Gestión de ventas:*
• /sell - Registrar nueva venta
• Te guiará paso a paso

🔹 *Consultas:*
• /accounts - Ver cuentas disponibles
• /clients - Lista de clientes
• /sales - Historial de ventas
• /expiring - Alertas de vencimiento

*Ejemplo de registro de cuenta:*
`Netflix|usuario@email.com|password123|Perfil 2`

*Plataformas soportadas:*
Netflix, Disney+, HBO Max, Amazon Prime, VIX, ChatGPT, Gemini, Blackbox, etc.
        """
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def add_account_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Inicia el proceso de agregar cuenta"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden agregar cuentas.")
            return ConversationHandler.END
        
        await update.message.reply_text(
            "📝 *Agregar nueva cuenta*\n\n"
            "Envía los datos en el siguiente formato:\n"
            "`Plataforma|Email|Contraseña|Tipo de perfil`\n\n"
            "*Ejemplo:*\n"
            "`Netflix|usuario@email.com|password123|Perfil 2`",
            parse_mode='Markdown'
        )
        return REGISTERING_ACCOUNT
    
    async def add_account_process(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Procesa la información de la cuenta"""
        try:
            data = update.message.text.split('|')
            if len(data) != 4:
                await update.message.reply_text(
                    "❌ Formato incorrecto. Usa: Plataforma|Email|Contraseña|Tipo de perfil"
                )
                return REGISTERING_ACCOUNT
            
            platform, email, password, profile_type = [item.strip() for item in data]
            
            account_id = self.db.add_account(platform, email, password, profile_type)
            
            await update.message.reply_text(
                f"✅ *Cuenta agregada exitosamente*\n\n"
                f"🆔 ID: {account_id}\n"
                f"📺 Plataforma: {platform}\n"
                f"📧 Email: {email}\n"
                f"👤 Perfil: {profile_type}",
                parse_mode='Markdown'
            )
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error al agregar cuenta: {str(e)}")
        
        return ConversationHandler.END
    
    async def sell_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Inicia el proceso de venta"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden registrar ventas.")
            return ConversationHandler.END
        
        await update.message.reply_text(
            "🛒 *Registrar nueva venta*\n\n"
            "Primero necesito los datos del cliente:\n"
            "Envía: `Nombre|Teléfono`\n\n"
            "*Ejemplo:*\n"
            "`Juan Pérez|+1234567890`",
            parse_mode='Markdown'
        )
        return REGISTERING_CLIENT
    
    async def register_client(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Registra o encuentra el cliente"""
        try:
            data = update.message.text.split('|')
            if len(data) != 2:
                await update.message.reply_text(
                    "❌ Formato incorrecto. Usa: Nombre|Teléfono"
                )
                return REGISTERING_CLIENT
            
            name, phone = [item.strip() for item in data]
            
            # Buscar o crear cliente
            client = self.db.get_client_by_phone(phone)
            if not client:
                client_id = self.db.add_client(name, phone, update.effective_user.id)
                client = {'id': client_id, 'name': name, 'phone': phone}
            else:
                client_id = client['id']
            
            context.user_data['client_id'] = client_id
            context.user_data['client_name'] = client['name']
            
            # Mostrar plataformas disponibles
            platforms = self.db.get_platforms_available()
            if not platforms:
                await update.message.reply_text("❌ No hay cuentas disponibles en este momento.")
                return ConversationHandler.END
            
            keyboard = []
            for platform in platforms:
                keyboard.append([InlineKeyboardButton(platform, callback_data=f"platform_{platform}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                f"👤 *Cliente:* {client['name']}\n"
                f"📱 *Teléfono:* {client['phone']}\n\n"
                f"Selecciona la plataforma:",
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
            
            return SELECTING_PLATFORM
            
        except Exception as e:
            await update.message.reply_text(f"❌ Error: {str(e)}")
            return ConversationHandler.END
    
    async def select_platform(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Selecciona la plataforma"""
        query = update.callback_query
        await query.answer()
        
        platform = query.data.replace("platform_", "")
        context.user_data['platform'] = platform
        
        # Obtener cuentas disponibles para esta plataforma
        accounts = self.db.get_available_accounts(platform)
        
        if not accounts:
            await query.edit_message_text(f"❌ No hay cuentas disponibles de {platform}")
            return ConversationHandler.END
        
        keyboard = []
        for account in accounts:
            button_text = f"{account['email']} - {account['profile_type'] or 'Sin tipo'}"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"account_{account['id']}")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"📺 *Plataforma seleccionada:* {platform}\n\n"
            f"Selecciona la cuenta:",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
        return SELECTING_ACCOUNT
    
    async def select_account(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Selecciona la cuenta"""
        query = update.callback_query
        await query.answer()
        
        account_id = int(query.data.replace("account_", ""))
        context.user_data['account_id'] = account_id
        
        # Obtener detalles de la cuenta
        accounts = self.db.get_available_accounts(context.user_data['platform'])
        selected_account = next((acc for acc in accounts if acc['id'] == account_id), None)
        
        if not selected_account:
            await query.edit_message_text("❌ Cuenta no encontrada")
            return ConversationHandler.END
        
        # Mostrar confirmación
        keyboard = [
            [InlineKeyboardButton("✅ Confirmar venta", callback_data="confirm_sale")],
            [InlineKeyboardButton("❌ Cancelar", callback_data="cancel_sale")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            f"🛒 *Confirmar venta*\n\n"
            f"👤 *Cliente:* {context.user_data['client_name']}\n"
            f"📺 *Plataforma:* {context.user_data['platform']}\n"
            f"📧 *Email:* {selected_account['email']}\n"
            f"👤 *Perfil:* {selected_account['profile_type'] or 'Sin tipo'}\n"
            f"⏰ *Válido por:* 30 días\n\n"
            f"¿Confirmar esta venta?",
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
        
        return CONFIRMING_SALE
    
    async def confirm_sale(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Confirma la venta"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "cancel_sale":
            await query.edit_message_text("❌ Venta cancelada")
            return ConversationHandler.END
        
        try:
            # Registrar la venta
            sale_id = self.db.record_sale(
                context.user_data['client_id'],
                context.user_data['account_id'],
                context.user_data['platform'],
                "Perfil 2",  # Podrías hacer esto configurable
                30  # 30 días de validez
            )
            
            await query.edit_message_text(
                f"✅ *Venta registrada exitosamente*\n\n"
                f"🆔 ID de venta: {sale_id}\n"
                f"👤 Cliente: {context.user_data['client_name']}\n"
                f"📺 Plataforma: {context.user_data['platform']}\n"
                f"⏰ Vence en: 30 días\n\n"
                f"Se enviará una alerta 1 día antes del vencimiento.",
                parse_mode='Markdown'
            )
            
        except Exception as e:
            await query.edit_message_text(f"❌ Error al registrar venta: {str(e)}")
        
        return ConversationHandler.END
    
    async def list_accounts(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lista las cuentas disponibles"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden ver las cuentas.")
            return
        
        accounts = self.db.get_available_accounts()
        
        if not accounts:
            await update.message.reply_text("📭 No hay cuentas disponibles")
            return
        
        text = "📺 *Cuentas disponibles:*\n\n"
        for account in accounts:
            text += f"🆔 {account['id']} | {account['platform']} | {account['email']} | {account['profile_type'] or 'Sin tipo'}\n"
        
        await update.message.reply_text(text, parse_mode='Markdown')
    
    async def list_clients(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lista los clientes"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden ver los clientes.")
            return
        
        # Esta función necesitaría ser implementada en database.py
        await update.message.reply_text("🔧 Función en desarrollo")
    
    async def list_sales(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Lista las ventas"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden ver las ventas.")
            return
        
        await update.message.reply_text("🔧 Función en desarrollo")
    
    async def check_expiring(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Verifica vencimientos próximos"""
        if not self.is_admin(update.effective_user.id):
            await update.message.reply_text("❌ Solo los administradores pueden ver los vencimientos.")
            return
        
        expiring = self.db.get_expiring_sales(1)  # Próximos 1 día
        
        if not expiring:
            await update.message.reply_text("✅ No hay vencimientos en los próximos días")
            return
        
        text = "⚠️ *Vencimientos próximos (1 día):*\n\n"
        for sale in expiring:
            text += f"👤 {sale['client_name']} | {sale['platform']} | {sale['profile_type']}\n"
            text += f"📱 {sale['client_phone']}\n\n"
        
        await update.message.reply_text(text, parse_mode='Markdown')
    
    async def cancel_operation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Cancela la operación actual"""
        await update.message.reply_text("❌ Operación cancelada")
        return ConversationHandler.END
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Maneja mensajes no reconocidos"""
        await update.message.reply_text(
            "🤔 No entiendo ese comando. Usa /help para ver los comandos disponibles."
        )
    
    def is_admin(self, user_id: int) -> bool:
        """Verifica si el usuario es administrador"""
        # Aquí podrías implementar una lista de administradores
        # Por ahora, todos los usuarios son administradores
        return True
    
    def start_alert_scheduler(self):
        """Inicia el sistema de alertas"""
        def run_scheduler():
            while True:
                schedule.run_pending()
                time.sleep(60)  # Verificar cada minuto
        
        # Programar verificación diaria a las 9:00 AM
        schedule.every().day.at("09:00").do(self.send_daily_alerts)
        
        # Ejecutar scheduler en hilo separado
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
    
    def send_daily_alerts(self):
        """Envía alertas diarias de vencimientos"""
        try:
            expiring = self.db.get_expiring_sales(1)
            
            if expiring:
                text = "⚠️ *ALERTA DE VENCIMIENTOS*\n\n"
                text += "Los siguientes servicios vencen mañana:\n\n"
                
                for sale in expiring:
                    text += f"👤 {sale['client_name']}\n"
                    text += f"📱 {sale['client_phone']}\n"
                    text += f"📺 {sale['platform']} - {sale['profile_type']}\n\n"
                
                # Enviar al chat de administrador
                if self.admin_chat_id:
                    # Aquí necesitarías implementar el envío de mensajes
                    pass
                    
        except Exception as e:
            logger.error(f"Error en alertas diarias: {e}")
    
    def run(self):
        """Ejecuta el bot"""
        logger.info("Iniciando PeliPup Bot...")
        self.application.run_polling()

def main():
    """Función principal"""
    # Obtener variables de entorno
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    admin_chat_id = os.getenv('ADMIN_CHAT_ID')
    
    if not token:
        print("ERROR: TELEGRAM_BOT_TOKEN no encontrado en las variables de entorno")
        return
    
    # Crear y ejecutar bot
    bot = PeliPupBot(token, admin_chat_id)
    bot.run()

if __name__ == '__main__':
    main()

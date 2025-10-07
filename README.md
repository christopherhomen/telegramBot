# 🎬 PeliPup Bot - Sistema de Gestión de Streaming

Bot de Telegram para gestionar tu negocio de venta de cuentas de streaming (Netflix, Disney+, HBO Max, etc.)

## 🚀 Características

- ✅ **Registro de cuentas**: Agrega cuentas de streaming con email, contraseña y tipo de perfil
- 🛒 **Gestión de ventas**: Registra ventas con información del cliente
- 👥 **Base de datos de clientes**: Mantén un registro de tus clientes
- ⏰ **Sistema de alertas**: Recibe notificaciones antes de que venzan los servicios
- 📊 **Reportes**: Consulta cuentas disponibles, clientes y ventas

## 📋 Requisitos

- Python 3.8+
- Token de bot de Telegram
- Cuenta de Telegram

## 🛠️ Instalación

1. **Clona el repositorio**
```bash
git clone https://github.com/christopherhomen/telegramBot.git
cd telegramBot
```

2. **Instala las dependencias**
```bash
pip install -r requirements.txt
```

3. **Configura las variables de entorno**
```bash
# Crea un archivo .env con:
TELEGRAM_BOT_TOKEN=tu_token_de_telegram
ADMIN_CHAT_ID=tu_chat_id_para_alertas
```

## 🚀 Despliegue en Railway (24/7 GRATIS)

### 1. **Conecta con Railway**
1. Ve a: https://railway.app
2. Haz clic en "Login"
3. Conecta con GitHub
4. Autoriza Railway

### 2. **Despliega tu bot**
1. En Railway, haz clic en "New Project"
2. Selecciona "Deploy from GitHub repo"
3. Elige este repositorio
4. Railway detectará automáticamente que es un bot de Python

### 3. **Configura variables de entorno**
En Railway, ve a "Variables" y agrega:
```
TELEGRAM_BOT_TOKEN=tu_token_aqui
ADMIN_CHAT_ID=tu_chat_id_aqui
```

### 4. **¡Listo!**
- Tu bot estará funcionando 24/7
- No necesitas tu PC
- Funciona desde cualquier dispositivo

## 🤖 Comandos disponibles

- `/start` - Mensaje de bienvenida
- `/help` - Guía de uso
- `/add_account` - Agregar cuenta de streaming
- `/sell` - Registrar venta
- `/accounts` - Ver cuentas disponibles
- `/expiring` - Ver vencimientos próximos

## 📱 Uso

### Agregar una cuenta:
```
/add_account
Netflix|usuario@email.com|password123|Perfil 2
```

### Registrar una venta:
```
/sell
Juan Pérez|+1234567890
```

## 🎯 ¡Tu bot funcionará 24/7!

Una vez desplegado en Railway, tu bot PeliPup funcionará:
- ✅ **24 horas al día**
- ✅ **7 días a la semana**
- ✅ **Sin depender de tu PC**
- ✅ **Desde cualquier dispositivo**

**¡Disfruta tu bot siempre activo! 🚀**

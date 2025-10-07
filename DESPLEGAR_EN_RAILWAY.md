# 🚀 Desplegar PeliPup Bot en Railway (24/7 GRATIS)

## 🎯 **¿Por qué Railway?**
- ✅ **GRATIS** para empezar
- ✅ **Siempre activo** (no se duerme)
- ✅ **Fácil de configurar**
- ✅ **No necesitas tu PC**

## 📋 **Pasos para desplegar:**

### 1. **Preparar el código**
```bash
# Tu código ya está listo, solo necesitas:
# - bot_railway.py (ya creado)
# - database.py (ya creado)
# - requirements.txt (ya creado)
# - Procfile (ya creado)
```

### 2. **Crear cuenta en Railway**
1. Ve a: https://railway.app
2. Haz clic en "Login"
3. Conecta con GitHub
4. Autoriza Railway

### 3. **Subir tu código a GitHub**
1. Ve a: https://github.com
2. Crea un nuevo repositorio llamado "pelipup-bot"
3. Sube todos los archivos:
   - `bot_railway.py`
   - `database.py`
   - `requirements.txt`
   - `Procfile`
   - `railway.json`

### 4. **Desplegar en Railway**
1. En Railway, haz clic en "New Project"
2. Selecciona "Deploy from GitHub repo"
3. Elige tu repositorio "pelipup-bot"
4. Railway detectará automáticamente que es un bot de Python

### 5. **Configurar variables de entorno**
En Railway, ve a "Variables" y agrega:
```
TELEGRAM_BOT_TOKEN=7384822073:AAFb-ztMxN2apEkP_szIKfPcnmq2GRcVAXQ
ADMIN_CHAT_ID=tu_chat_id_aqui
```

### 6. **¡Listo!**
- Tu bot estará funcionando 24/7
- No necesitas tu PC
- Funciona desde cualquier dispositivo

## 🔧 **Configuración alternativa (más fácil):**

### **Opción A: Railway CLI**
```bash
# Instalar Railway CLI
npm install -g @railway/cli

# Login
railway login

# Desplegar
railway deploy
```

### **Opción B: Render (alternativa)**
1. Ve a: https://render.com
2. Conecta con GitHub
3. Selecciona tu repositorio
4. Configura las variables de entorno
5. ¡Despliega!

## 📱 **Después del despliegue:**

1. **Tu bot funcionará 24/7**
2. **No necesitas tu PC**
3. **Funciona desde cualquier dispositivo**
4. **Recibe alertas automáticas**

## 💰 **Costos:**

- **Railway:** $0/mes (con límites)
- **Render:** $0/mes (con límites)
- **Heroku:** $0/mes (se duerme)

## 🎯 **¡Tu bot estará funcionando 24/7!**

Una vez desplegado, tu bot PeliPup funcionará:
- ✅ **24 horas al día**
- ✅ **7 días a la semana**
- ✅ **Sin depender de tu PC**
- ✅ **Desde cualquier dispositivo**

**¡Disfruta tu bot siempre activo! 🚀**

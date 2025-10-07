import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class DatabaseManager:
    def __init__(self, db_path: str = "pelipup_bot.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos con las tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla de cuentas disponibles
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                profile_type TEXT,
                is_available BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de clientes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                telegram_user_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de ventas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER,
                account_id INTEGER,
                platform TEXT NOT NULL,
                profile_type TEXT,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expiration_date TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (client_id) REFERENCES clients (id),
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_account(self, platform: str, email: str, password: str, profile_type: str = None) -> int:
        """Agrega una nueva cuenta disponible"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO accounts (platform, email, password, profile_type)
            VALUES (?, ?, ?, ?)
        ''', (platform, email, password, profile_type))
        
        account_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return account_id
    
    def get_available_accounts(self, platform: str = None) -> List[Dict]:
        """Obtiene cuentas disponibles, opcionalmente filtradas por plataforma"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if platform:
            cursor.execute('''
                SELECT id, platform, email, profile_type 
                FROM accounts 
                WHERE is_available = 1 AND platform = ?
            ''', (platform,))
        else:
            cursor.execute('''
                SELECT id, platform, email, profile_type 
                FROM accounts 
                WHERE is_available = 1
            ''')
        
        accounts = []
        for row in cursor.fetchall():
            accounts.append({
                'id': row[0],
                'platform': row[1],
                'email': row[2],
                'profile_type': row[3]
            })
        
        conn.close()
        return accounts
    
    def add_client(self, name: str, phone: str, telegram_user_id: int = None) -> int:
        """Agrega un nuevo cliente"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO clients (name, phone, telegram_user_id)
                VALUES (?, ?, ?)
            ''', (name, phone, telegram_user_id))
            
            client_id = cursor.lastrowid
            conn.commit()
            return client_id
        except sqlite3.IntegrityError:
            # Cliente ya existe, obtener su ID
            cursor.execute('SELECT id FROM clients WHERE phone = ?', (phone,))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else None
        finally:
            conn.close()
    
    def get_client_by_phone(self, phone: str) -> Optional[Dict]:
        """Obtiene un cliente por su número de teléfono"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, phone, telegram_user_id FROM clients WHERE phone = ?', (phone,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'name': result[1],
                'phone': result[2],
                'telegram_user_id': result[3]
            }
        return None
    
    def record_sale(self, client_id: int, account_id: int, platform: str, 
                   profile_type: str, days_valid: int = 30) -> int:
        """Registra una nueva venta"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Calcular fecha de vencimiento
        expiration_date = datetime.now() + timedelta(days=days_valid)
        
        cursor.execute('''
            INSERT INTO sales (client_id, account_id, platform, profile_type, expiration_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (client_id, account_id, platform, profile_type, expiration_date))
        
        sale_id = cursor.lastrowid
        
        # Marcar cuenta como no disponible
        cursor.execute('UPDATE accounts SET is_available = 0 WHERE id = ?', (account_id,))
        
        conn.commit()
        conn.close()
        return sale_id
    
    def get_expiring_sales(self, days_ahead: int = 1) -> List[Dict]:
        """Obtiene ventas que vencen en los próximos días"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        target_date = datetime.now() + timedelta(days=days_ahead)
        
        cursor.execute('''
            SELECT s.id, c.name, c.phone, s.platform, s.profile_type, s.expiration_date
            FROM sales s
            JOIN clients c ON s.client_id = c.id
            WHERE s.is_active = 1 
            AND DATE(s.expiration_date) = DATE(?)
        ''', (target_date,))
        
        expiring = []
        for row in cursor.fetchall():
            expiring.append({
                'sale_id': row[0],
                'client_name': row[1],
                'client_phone': row[2],
                'platform': row[3],
                'profile_type': row[4],
                'expiration_date': row[5]
            })
        
        conn.close()
        return expiring
    
    def get_client_sales(self, client_id: int) -> List[Dict]:
        """Obtiene todas las ventas de un cliente"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT s.id, s.platform, s.profile_type, s.sale_date, s.expiration_date, s.is_active
            FROM sales s
            WHERE s.client_id = ?
            ORDER BY s.sale_date DESC
        ''', (client_id,))
        
        sales = []
        for row in cursor.fetchall():
            sales.append({
                'sale_id': row[0],
                'platform': row[1],
                'profile_type': row[2],
                'sale_date': row[3],
                'expiration_date': row[4],
                'is_active': row[5]
            })
        
        conn.close()
        return sales
    
    def get_platforms_available(self) -> List[str]:
        """Obtiene lista de plataformas disponibles"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT platform 
            FROM accounts 
            WHERE is_available = 1
        ''')
        
        platforms = [row[0] for row in cursor.fetchall()]
        conn.close()
        return platforms

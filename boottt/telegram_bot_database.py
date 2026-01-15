import sqlite3
from datetime import datetime
import json

class Database:
    def __init__(self, db_file='bot_database.db'):
        self.db_file = db_file
        self.init_database()
    
    def get_connection(self):
        """Criar conexão com o banco"""
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Inicializar tabelas do banco de dados"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabela de usuários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                registration_date TEXT,
                is_banned INTEGER DEFAULT 0
            )
        ''')
        
        # Tabela de grupos/canais
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER,
                link TEXT,
                name TEXT,
                description TEXT,
                members INTEGER,
                status TEXT DEFAULT 'pending',
                chat_id INTEGER,
                created_at TEXT,
                approved_at TEXT,
                FOREIGN KEY (owner_id) REFERENCES users(user_id)
            )
        ''')
        
        # Tabela de estatísticas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                total_users INTEGER,
                total_groups INTEGER,
                approved_groups INTEGER,
                pending_groups INTEGER
            )
        ''')
        
        # Tabela de mensagens broadcast
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS broadcasts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER,
                message TEXT,
                sent_at TEXT,
                recipients INTEGER
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_id, username, first_name):
        """Adicionar ou atualizar usuário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name, registration_date)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, first_name, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
    
    def add_group(self, owner_id, link, name, description, members):
        """Adicionar novo grupo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO groups (owner_id, link, name, description, members, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'pending', ?)
        ''', (owner_id, link, name, description, members, datetime.now().isoformat()))
        
        group_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return group_id
    
    def get_user_groups(self, user_id):
        """Obter grupos de um usuário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM groups WHERE owner_id = ? ORDER BY created_at DESC
        ''', (user_id,))
        
        groups = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return groups
    
    def get_group_by_id(self, group_id):
        """Obter grupo por ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM groups WHERE id = ?', (group_id,))
        group = cursor.fetchone()
        conn.close()
        
        return dict(group) if group else None
    
    def approve_group(self, group_id):
        """Aprovar grupo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE groups SET status = 'approved', approved_at = ? WHERE id = ?
        ''', (datetime.now().isoformat(), group_id))
        
        conn.commit()
        conn.close()
    
    def reject_group(self, group_id):
        """Rejeitar grupo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE groups SET status = 'rejected' WHERE id = ?
        ''', (group_id,))
        
        conn.commit()
        conn.close()
    
    def remove_group(self, group_id):
        """Remover grupo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM groups WHERE id = ?', (group_id,))
        
        conn.commit()
        conn.close()
    
    def get_approved_groups(self):
        """Obter todos os grupos aprovados ordenados por membros"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM groups 
            WHERE status = 'approved' 
            ORDER BY members DESC
        ''')
        
        groups = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return groups
    
    def get_pending_groups(self):
        """Obter grupos pendentes de aprovação"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM groups 
            WHERE status = 'pending' 
            ORDER BY created_at ASC
        ''')
        
        groups = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return groups
    
    def get_ranking(self, limit=20):
        """Obter ranking de grupos por número de membros"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM groups 
            WHERE status = 'approved' 
            ORDER BY members DESC 
            LIMIT ?
        ''', (limit,))
        
        groups = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return groups
    
    def get_all_users(self):
        """Obter todos os usuários"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE is_banned = 0')
        users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return users
    
    def get_all_group_chats(self):
        """Obter todos os chats de grupos aprovados"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT DISTINCT chat_id FROM groups 
            WHERE status = 'approved' AND chat_id IS NOT NULL
        ''')
        
        chats = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return chats
    
    def update_group_members(self, group_id, members):
        """Atualizar número de membros de um grupo"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE groups SET members = ? WHERE id = ?
        ''', (members, group_id))
        
        conn.commit()
        conn.close()
    
    def get_stats(self):
        """Obter estatísticas do bot"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total de usuários
        cursor.execute('SELECT COUNT(*) as total FROM users WHERE is_banned = 0')
        total_users = cursor.fetchone()['total']
        
        # Total de grupos
        cursor.execute('SELECT COUNT(*) as total FROM groups')
        total_groups = cursor.fetchone()['total']
        
        # Grupos aprovados
        cursor.execute("SELECT COUNT(*) as total FROM groups WHERE status = 'approved'")
        approved_groups = cursor.fetchone()['total']
        
        # Grupos pendentes
        cursor.execute("SELECT COUNT(*) as total FROM groups WHERE status = 'pending'")
        pending_groups = cursor.fetchone()['total']
        
        # Grupos rejeitados
        cursor.execute("SELECT COUNT(*) as total FROM groups WHERE status = 'rejected'")
        rejected_groups = cursor.fetchone()['total']
        
        conn.close()
        
        return {
            'total_users': total_users,
            'total_groups': total_groups,
            'approved_groups': approved_groups,
            'pending_groups': pending_groups,
            'rejected_groups': rejected_groups
        }
    
    def add_broadcast(self, admin_id, message, recipients):
        """Registrar broadcast enviado"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO broadcasts (admin_id, message, sent_at, recipients)
            VALUES (?, ?, ?, ?)
        ''', (admin_id, message, datetime.now().isoformat(), recipients))
        
        conn.commit()
        conn.close()
    
    def ban_user(self, user_id):
        """Banir usuário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET is_banned = 1 WHERE user_id = ?', (user_id,))
        
        conn.commit()
        conn.close()
    
    def unban_user(self, user_id):
        """Desbanir usuário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('UPDATE users SET is_banned = 0 WHERE user_id = ?', (user_id,))
        
        conn.commit()
        conn.close()
    
    def is_user_banned(self, user_id):
        """Verificar se usuário está banido"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT is_banned FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result['is_banned'] == 1 if result else False
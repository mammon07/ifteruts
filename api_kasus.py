import psycopg2
import psycopg2.extras # Untuk mengubah hasil query menjadi dictionary
import jwt # Untuk JSON Web Token
import datetime
# TIDAK PERLU bcrypt, sesuai permintaan Yang Mulia
from functools import wraps
from flask import Flask, request, jsonify, g # g (global) untuk menyimpan info user

app = Flask(__name__)

# --- 👑 KONFIGURASI DATABASE YANG MULIA 👑 ---
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "dbd"
DB_USER = "postgres"
DB_PASS = "KidzKidz123" # Sesuai kode terakhir Yang Mulia
# -----------------------------------------------

# --- 🔑 KONFIGURASI TOKEN 🔑 ---
app.config['SECRET_KEY'] = 'kunci-rahasia-kerajaan-yang-sangat-sulit-ditebak'
# -----------------------------------------------

def get_db_connection():
    """Membuka koneksi ke database PostgreSQL."""
    try:
        conn_string = f"dbname='{DB_NAME}' user='{DB_USER}' password='{DB_PASS}' host='{DB_HOST}' port='{DB_PORT}'"
        conn = psycopg2.connect(conn_string)
        # Menggunakan RealDictCursor agar hasil query berupa dictionary
        return conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    except Exception as e:
        print(f"Error koneksi database: {e}")
        return None, None

def log_activity(user_id, action_type, status, target_table=None, record_identifier=None, details=None):
    """Fungsi helper untuk mencatat log ke database."""
    ip_address = request.remote_addr
    conn, cursor = None, None
    try:
        conn, cursor = get_db_connection()
        if conn is None:
            print("LOGGING FAILED: Could not connect to DB")
            return

        query = """
        INSERT INTO admin_activity_logs 
        (user_id, ip_address, action_type, status, target_table, record_identifier, details)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (user_id, ip_address, action_type, status, target_table, record_identifier, details)
        cursor.execute(query, params)
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"LOGGING FAILED: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# --- 🔐 DECORATOR: Memeriksa Token 🔐 ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            try:
                # Ambil token dari header: "Bearer <token>"
                token = request.headers['Authorization'].split(" ")[1]
            except IndexError:
                return jsonify({"error": "Format token salah. Gunakan 'Bearer <token>'"}), 401

        if not token:
            return jsonify({"error": "Token tidak ada (Akses Ditolak)"}), 401

        try:
            # Decode token
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            # Simpan data user di global 'g' untuk dipakai di endpoint
            g.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token sudah kadaluwarsa"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Token tidak valid"}), 401
        
        return f(*args, **kwargs)
    return decorated

# --- 👮 DECORATOR: Memeriksa Role 👮 ---
def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in g:
                # Ini seharusnya sudah ditangani token_required, tapi untuk keamanan
                return jsonify({"error": "Otentikasi diperlukan"}), 401
            
            if g.user['role'] not in roles:
                log_activity(g.user['user_id'], 'ACCESS_DENIED', 'FAILURE', details=f"User {g.user['username']} mencoba akses terlarang ke {request.path}")
                return jsonify({"error": "Akses ditolak. Anda tidak memiliki izin untuk aksi ini."}), 403 # Forbidden
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# --- 🗺️ FUNGSI HELPER: Cek Wilayah 🗺️ ---
def check_region_permission(user, target_kode_kabupaten_kota):
    """Memeriksa apakah admin memiliki izin untuk wilayah tersebut."""
    if user['role'] == 'master_admin':
        # Master admin bisa melakukan apa saja
        return True
    
    if user['role'] == 'admin':
        if not target_kode_kabupaten_kota:
            return False # Admin tidak bisa membuat data tanpa kode kabupaten/kota
            
        # --- PERUBAHAN ---
        # Cek region_kode dari token, BUKAN dari database baru
        # Pastikan tipe datanya konsisten (keduanya string atau keduanya int)
        try:
            # user['region_kode'] dari token (bisa jadi int)
            # target_kode_kabupaten_kota dari JSON (bisa jadi int atau string)
            return str(user.get('region_kode')) == str(target_kode_kabupaten_kota)
        except Exception:
            return False # Gagal membandingkan
            
    return False # Role lain (jika ada)

# --- 🚀 ENDPOINT BARU: Login (TANPA HASHING, DENGAN REGION_KODE DI TOKEN) 🚀 ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username dan password diperlukan"}), 400

    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500

    try:
        # Pastikan kolom 'password_text' ada di tabel 'users'
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()

        if not user:
            log_activity(user_id=None, action_type='LOGIN_FAIL', status='FAILURE', details=f"User tidak ditemukan: {username}")
            return jsonify({"error": "Username atau password salah"}), 401

        # --- PERUBAHAN SESUAI TITAH YANG MULIA ---
        if password == user['password_text']:
            
            # --- PENAMBAHAN LOGIKA REGION ---
            # Ambil region_kode JIKA rolenya 'admin'
            region_kode = None
            if user['role'] == 'admin':
                cursor.execute("SELECT region_kode FROM admin_region_permissions WHERE user_id = %s", (user['id'],))
                region_data = cursor.fetchone()
                if region_data:
                    region_kode = region_data['region_kode'] # Ini adalah int
            # ---------------------------------
            
            # Password benar! Buat token.
            token_payload = {
                'user_id': user['id'],
                'role': user['role'],
                'username': user['username'],
                'region_kode': region_kode, # <-- DISISIPKAN DI SINI
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24) # Token berlaku 24 jam
            }
            token = jwt.encode(token_payload, app.config['SECRET_KEY'], algorithm="HS256")
            
            log_activity(user_id=user['id'], action_type='LOGIN_SUCCESS', status='SUCCESS')
            return jsonify({"message": "Login berhasil", "token": token}), 200
        else:
            log_activity(user_id=user['id'], action_type='LOGIN_FAIL', status='FAILURE', details="Password salah")
            return jsonify({"error": "Username atau password salah"}), 401
            
    except KeyError:
        return jsonify({"error": "Kesalahan server: Kolom 'password_text' tidak ditemukan. Mohon jalankan perintah ALTER TABLE."}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- 🚀 ENDPOINT BARU: Logs (Hanya Master Admin) 🚀 ---
@app.route('/admin/logs', methods=['GET'])
@token_required
@role_required(roles=['master_admin'])
def get_admin_logs():
    """Membaca log aktivitas (hanya master admin)."""
    limit = request.args.get('limit', 100)
    
    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500

    try:
        cursor.execute("SELECT * FROM admin_activity_logs ORDER BY log_time DESC LIMIT %s", (limit,))
        logs = cursor.fetchall()
        return jsonify(logs), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- ENDPOINT UTAMA (DIMODIFIKASI) ---

@app.route('/', methods=['GET'])
def home():
    return "Selamat datang di API Kasus DBD Jawa Barat."

# --- CREATE (DILINDUNGI + LOGGING + CEK WILAYAH) ---
@app.route('/kasus_dbd', methods=['POST'])
@token_required
@role_required(roles=['admin', 'master_admin'])
def create_kasus():
    """Membuat data kasus DBD baru (perlu token & role)."""
    data = request.get_json()
    user = g.user # Ambil info user dari token
    target_region = data.get('kode_kabupaten_kota')

    # 1. Cek Izin Wilayah
    if not check_region_permission(user, target_region):
        log_activity(user['user_id'], 'CREATE', 'FAILURE', 'kasus_dbd_jabar', f"kode_kab={target_region}", f"Ditolak: Tidak punya izin untuk wilayah {target_region}")
        return jsonify({"error": "Akses ditolak. Anda tidak memiliki izin untuk wilayah ini."}), 403
        
    # 2. Proses Insert (Jika diizinkan)
    kolom = ['kode_provinsi', 'nama_provinsi', 'kode_kabupaten_kota', 
             'nama_kabupaten_kota', 'jumlah_kasus', 'satuan', 'tahun']
    
    query_cols = [col for col in kolom if col in data]
    query_values_placeholder = ['%s'] * len(query_cols)
    params = [data[col] for col in query_cols]
            
    if not query_cols:
        return jsonify({"error": "Tidak ada data yang diberikan"}), 400

    # RETURNING id digunakan untuk PostgreSQL agar mengembalikan id yang baru dibuat
    query = f"INSERT INTO kasus_dbd_jabar ({', '.join(query_cols)}) VALUES ({', '.join(query_values_placeholder)}) RETURNING id"

    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500
        
    try:
        cursor.execute(query, tuple(params))
        new_id = cursor.fetchone()['id']
        conn.commit()
        
        # 3. Log Sukses
        log_activity(user['user_id'], 'CREATE', 'SUCCESS', 'kasus_dbd_jabar', f"id={new_id}")
        return jsonify({"message": "Data berhasil dibuat", "id": new_id}), 201
    except Exception as e:
        conn.rollback()
        # 3. Log Gagal
        log_activity(user['user_id'], 'CREATE', 'FAILURE', 'kasus_dbd_jabar', details=str(e))
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- READ (Semua Data - GUEST BISA) ---
@app.route('/kasus_dbd', methods=['GET'])
def get_all_kasus():
    """Membaca semua data kasus (akses GUEST)."""
    limit = request.args.get('limit', 10000) # Tingkatkan limit untuk dashboard
    
    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500

    try:
        cursor.execute("SELECT * FROM kasus_dbd_jabar ORDER BY id LIMIT %s", (limit,))
        data = cursor.fetchall()
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- READ (Satu Data - GUEST BISA) ---
@app.route('/kasus_dbd/<int:id>', methods=['GET'])
def get_kasus_by_id(id):
    """Membaca satu data kasus berdasarkan ID (akses GUEST)."""
    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500
        
    try:
        cursor.execute("SELECT * FROM kasus_dbd_jabar WHERE id = %s", (id,))
        data = cursor.fetchone()
        
        if data is None:
            return jsonify({"error": "Data tidak ditemukan"}), 404
        else:
            return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- UPDATE (DILINDUNGI + LOGGING + CEK WILAYAH) ---
@app.route('/kasus_dbd/<int:id>', methods=['PUT', 'PATCH'])
@token_required
@role_required(roles=['admin', 'master_admin'])
def update_kasus(id):
    """Memperbarui data kasus berdasarkan ID (perlu token & role)."""
    data = request.get_json()
    user = g.user
    
    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500

    try:
        # 1. Ambil data yang ada untuk cek wilayah
        cursor.execute("SELECT * FROM kasus_dbd_jabar WHERE id = %s", (id,))
        existing_record = cursor.fetchone()
        
        if not existing_record:
            return jsonify({"error": "Data tidak ditemukan"}), 404

        # 2. Cek Izin Wilayah ASAL
        if not check_region_permission(user, existing_record['kode_kabupaten_kota']):
            log_activity(user['user_id'], 'UPDATE', 'FAILURE', 'kasus_dbd_jabar', f"id={id}", "Ditolak: Tidak punya izin untuk wilayah ini.")
            return jsonify({"error": "Akses ditolak. Anda tidak memiliki izin untuk wilayah ini."}), 403

        # 3. (Opsional) Cek jika admin mencoba PINDAH wilayah
        if 'kode_kabupaten_kota' in data and not check_region_permission(user, data['kode_kabupaten_kota']):
             log_activity(user['user_id'], 'UPDATE', 'FAILURE', 'kasus_dbd_jabar', f"id={id}", f"Ditolak: Mencoba pindah ke wilayah {data['kode_kabupaten_kota']} tanpa izin.")
             return jsonify({"error": f"Akses ditolak. Anda tidak memiliki izin untuk memindahkan data ke wilayah {data['kode_kabupaten_kota']}."}), 403

        # 4. Proses Update
        set_clauses = [f"{key} = %s" for key in data.keys() if key != 'id']
        
        # Perlu mengekstrak values dalam urutan yang sama dengan keys
        params = []
        for key in data.keys():
            if key != 'id':
                params.append(data[key])
        
        params.append(id)
                
        if not set_clauses:
            return jsonify({"error": "Tidak ada data untuk diperbarui"}), 400
            
        query = f"UPDATE kasus_dbd_jabar SET {', '.join(set_clauses)} WHERE id = %s"
        
        cursor.execute(query, tuple(params))
        conn.commit()
        
        # 5. Log Sukses
        log_activity(user['user_id'], 'UPDATE', 'SUCCESS', 'kasus_dbd_jabar', f"id={id}", f"Data diubah: {list(data.keys())}")
        return jsonify({"message": f"Data dengan id {id} berhasil diperbarui"}), 200
            
    except Exception as e:
        conn.rollback()
        log_activity(user['user_id'], 'UPDATE', 'FAILURE', 'kasus_dbd_jabar', f"id={id}", details=str(e))
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# --- DELETE (DILINDUNGI + LOGGING + CEK WILAYAH) ---
@app.route('/kasus_dbd/<int:id>', methods=['DELETE'])
@token_required
@role_required(roles=['admin', 'master_admin'])
def delete_kasus(id):
    """Menghapus data kasus berdasarkan ID (perlu token & role)."""
    user = g.user
    
    conn, cursor = get_db_connection()
    if conn is None:
        return jsonify({"error": "Koneksi database gagal"}), 500
        
    try:
        # 1. Ambil data yang ada untuk cek wilayah
        cursor.execute("SELECT * FROM kasus_dbd_jabar WHERE id = %s", (id,))
        existing_record = cursor.fetchone()
        
        if not existing_record:
            return jsonify({"error": "Data tidak ditemukan"}), 404

        # 2. Cek Izin Wilayah
        if not check_region_permission(user, existing_record['kode_kabupaten_kota']):
            log_activity(user['user_id'], 'DELETE', 'FAILURE', 'kasus_dbd_jabar', f"id={id}", "Ditolak: Tidak punya izin untuk wilayah ini.")
            return jsonify({"error": "Akses ditolak. Anda tidak memiliki izin untuk wilayah ini."}), 403

        # 3. Proses Delete
        cursor.execute("DELETE FROM kasus_dbd_jabar WHERE id = %s", (id,))
        conn.commit()
        
        if cursor.rowcount == 0:
            # Ini seharusnya tidak terjadi karena kita sudah cek di atas
            return jsonify({"error": "Data tidak ditemukan"}), 404
        else:
            # 4. Log Sukses
            log_activity(user['user_id'], 'DELETE', 'SUCCESS', 'kasus_dbd_jabar', f"id={id}", f"Data {existing_record['nama_kabupaten_kota']} tahun {existing_record['tahun']} dihapus.")
            return jsonify({"message": f"Data dengan id {id} berhasil dihapus"}), 200
            
    except Exception as e:
        conn.rollback()
        log_activity(user['user_id'], 'DELETE', 'FAILURE', 'kasus_dbd_jabar', f"id={id}", details=str(e))
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    # Yang Mulia perlu install library-library ini:
    # pip install Flask psycopg2-binary PyJWT
    print("Menjalankan API Kasus DBD Jawa Barat (Dengan JWT + Roles)...")
    app.run(debug=True, port=5000)
import pygame
import random
import sys
from collections import deque

pygame.init()

LEBAR = 300
TINGGI = 600
layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("LineCrush")

clock = pygame.time.Clock()
WARNA_LATAR = (20, 20, 35)

waktu_jatuh = 0
INTERVAL_JATUH = 500  # dalam milidetik (500 ms = 0.5 detik)

game_over = False
skor = 0
font_game_over = pygame.font.SysFont(None, 40)
font_skor = pygame.font.SysFont(None, 28)
font_restart = pygame.font.SysFont(None, 24)

UKURAN_KOTAK = 30
KOLOM = LEBAR // UKURAN_KOTAK    # 10
BARIS = TINGGI // UKURAN_KOTAK  # 20
WARNA_GARIS = (50, 50, 75)

grid = [[0 for _ in range(KOLOM)] for _ in range(BARIS)]

# warna balok
DAFTAR_WARNA = [
    (0, 220, 255),   # cyan
    (255, 210, 50),  # kuning
    (180, 100, 255), # ungu
    (255, 130, 60),  # oranye
]

# bentuk balok (nama, koordinat relatif)
BENTUK_BLOK = [
    ("O", [(0, 0), (1, 0), (0, 1), (1, 1)]),
    ("I", [(-1, 0), (0, 0), (1, 0), (2, 0)]),
    ("T", [(0, 0), (-1, 0), (1, 0), (0, 1)]),
    ("L", [(-1, 0), (0, 0), (1, 0), (1, 1)]),
]


def buat_balok_acak():
    nama, bentuk = random.choice(BENTUK_BLOK)
    warna = random.choice(DAFTAR_WARNA)
    return nama, bentuk, warna


# Modul 7: Struktur Data Queue (FIFO) untuk antrean 3 balok berikutnya
antrean_balok = deque()
for _ in range(3):
    antrean_balok.append(buat_balok_acak())  # enqueue


def ambil_balok_berikutnya():
    balok_keluar = antrean_balok.popleft()      # dequeue (ambil paling depan)
    antrean_balok.append(buat_balok_acak())     # enqueue (tambah ke paling belakang)
    return balok_keluar


nama_aktif, balok_aktif, warna_aktif = ambil_balok_berikutnya()
posisi_balok = [4, 0]  # [kolom_x, baris_y] -> mulai di tengah atas


def gambar_grid():
    for r in range(BARIS):
        for c in range(KOLOM):
            rect = pygame.Rect(
                c * UKURAN_KOTAK,
                r * UKURAN_KOTAK,
                UKURAN_KOTAK,
                UKURAN_KOTAK,
            )
            if grid[r][c] != 0:
                pygame.draw.rect(
                    layar,
                    grid[r][c],
                    pygame.Rect(
                        c * UKURAN_KOTAK + 1,
                        r * UKURAN_KOTAK + 1,
                        UKURAN_KOTAK - 2,
                        UKURAN_KOTAK - 2,
                    ),
                )
            pygame.draw.rect(layar, WARNA_GARIS, rect, 1)


def gambar_balok():
    bx, by = posisi_balok
    for dx, dy in balok_aktif:
        x = (bx + dx) * UKURAN_KOTAK
        y = (by + dy) * UKURAN_KOTAK
        rect = pygame.Rect(x + 1, y + 1, UKURAN_KOTAK - 2, UKURAN_KOTAK - 2)
        pygame.draw.rect(layar, warna_aktif, rect)


def kunci_balok():
    bx, by = posisi_balok
    for dx, dy in balok_aktif:
        grid[by + dy][bx + dx] = warna_aktif


def posisi_valid(bentuk, pos):
    bx, by = pos
    for dx, dy in bentuk:
        x = bx + dx
        y = by + dy
        if x < 0 or x >= KOLOM or y >= BARIS:
            return False
        if y >= 0 and grid[y][x] != 0:
            return False
    return True


def hapus_baris_penuh():
    global grid
    grid_baru = [row for row in grid if any(cell == 0 for cell in row)]
    baris_terhapus = BARIS - len(grid_baru)
    for _ in range(baris_terhapus):
        grid_baru.insert(0, [0 for _ in range(KOLOM)])
    grid = grid_baru
    return baris_terhapus

# fungsi untuk me reset tampilan jendela waktu tombol spasi di pencet
def reset_game():
    global grid, skor, waktu_jatuh, game_over
    global nama_aktif, balok_aktif, warna_aktif, posisi_balok, antrean_balok

    grid = [[0 for _ in range(KOLOM)] for _ in range(BARIS)]
    skor = 0
    waktu_jatuh = 0
    game_over = False

    antrean_balok = deque()
    for _ in range(3):
        antrean_balok.append(buat_balok_acak())

    nama_aktif, balok_aktif, warna_aktif = ambil_balok_berikutnya()
    posisi_balok = [4, 0]


def gambar_game_over():
    teks = font_game_over.render("GAME OVER!!!", True, (255, 80, 100))
    rect = teks.get_rect(center=(LEBAR // 2, TINGGI // 2 - 15))
    layar.blit(teks, rect)

# ini buat menampilkan tulisan "Tekan Tombol Spasi untuk Restart" waktu game over
    teks_restart = font_restart.render("Tekan Tombol Spasi untuk Restart", True, (130, 200, 255))
    rect_restart = teks_restart.get_rect(center=(LEBAR // 2, TINGGI // 2 + 22))
    layar.blit(teks_restart, rect_restart)


def gambar_info():
    teks_skor = font_skor.render(f"Skor: {skor}", True, (230, 235, 255))
    layar.blit(teks_skor, (10, 10))

    # Peek elemen paling depan pada queue (antrean_balok[0])
    nama_next, _, warna_next = antrean_balok[0]
    teks_next = font_skor.render(f"Next: {nama_next}", True, warna_next)
    layar.blit(teks_next, (LEBAR - teks_next.get_width() - 10, 10))


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if not game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                pos_baru = [posisi_balok[0] - 1, posisi_balok[1]]
                if posisi_valid(balok_aktif, pos_baru):
                    posisi_balok = pos_baru
            elif event.key == pygame.K_RIGHT:
                pos_baru = [posisi_balok[0] + 1, posisi_balok[1]]
                if posisi_valid(balok_aktif, pos_baru):
                    posisi_balok = pos_baru
            elif event.key == pygame.K_UP:
                balok_putar = [(-dy, dx) for dx, dy in balok_aktif]
                if posisi_valid(balok_putar, posisi_balok):
                    balok_aktif = balok_putar
            elif event.key == pygame.K_DOWN:
                pos_turun = [posisi_balok[0], posisi_balok[1] + 1]
                if posisi_valid(balok_aktif, pos_turun):
                    posisi_balok = pos_turun
                    waktu_jatuh = 0
        elif game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                reset_game()

    if not game_over:
        waktu_jatuh += clock.get_time()
        if waktu_jatuh >= INTERVAL_JATUH:
            waktu_jatuh = 0
            pos_turun = [posisi_balok[0], posisi_balok[1] + 1]
            if posisi_valid(balok_aktif, pos_turun):
                posisi_balok = pos_turun
            else:
                kunci_balok()
                baris_hapus = hapus_baris_penuh()
                if baris_hapus > 0:
                    skor += baris_hapus * 100
                nama_aktif, balok_aktif, warna_aktif = ambil_balok_berikutnya()
                posisi_balok = [4, 0]
                if not posisi_valid(balok_aktif, posisi_balok):
                    game_over = True

    layar.fill(WARNA_LATAR)
    gambar_grid()
    gambar_info()
    if not game_over:
        gambar_balok()
    else:
        gambar_game_over()
    pygame.display.update()
    clock.tick(60)
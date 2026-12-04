import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
import tkinter as tk
from tkinter import filedialog
import os

# 1. Выбор файла
def select_file():
    # Скрываем основное окно tkinter
    root = tk.Tk()
    root.withdraw()
    
    print("Открывается окно выбора файла...")
    file_path = filedialog.askopenfilename(
        title="Выберите файл с данными",
        filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
    )
    return file_path

# 2. Основная логика программы
def main():
    file_path = select_file()
    
    if not file_path:
        print("Файл не выбран. Программа завершена.")
        return

    print(f"\nВыбран файл: {file_path}")
    
    # Чтение файла
    try:
        if file_path.endswith('.csv'):
            # Пробуем прочитать с разделителем-запятой, если не получается — с точкой с запятой
            try:
                df = pd.read_csv(file_path, sep=',')
                if df.shape[1] < 2:
                    df = pd.read_csv(file_path, sep=';')
            except:
                df = pd.read_csv(file_path, sep=';')
        else:
            df = pd.read_excel(file_path)
            
        print("\nПервые 5 строк данных:")
        print(df.head())
        
    except Exception as e:
        print(f"Ошибка при чтении файла: {e}")
        return

    # Извлечение данных (берем первый и второй числовые столбцы)
    numeric_df = df.select_dtypes(include=[np.number])
    
    if numeric_df.shape[1] < 2:
        print("Ошибка: В файле должно быть минимум 2 числовых столбца.")
        return
        
    concentration = numeric_df.iloc[:, 0].values
    intensity = numeric_df.iloc[:, 1].values

    # 3. Расчет регрессии
    slope, intercept, r_value, p_value, std_err = stats.linregress(concentration, intensity)
    
    print("\n=== РЕЗУЛЬТАТЫ АНАЛИЗА ===")
    print(f"Уравнение: I = {slope:.4f} * C + {intercept:.4f}")
    print(f"Коэффициент детерминации (R^2): {r_value**2:.4f}")

    # Ввод неизвестной яркости для расчета концентрации
    print("\n--- Анализ неизвестного образца ---")
    try:
        unknown_intensity = float(input("Введите измеренную интенсивность (яркость) неизвестного раствора: "))
        
        if slope == 0:
            print("Ошибка: Наклон линии равен нулю, расчет невозможен.")
            return
            
        conc_unknown = (unknown_intensity - intercept) / slope
        print(f"Рассчитанная концентрация: {conc_unknown:.4f} мг/л")
    except ValueError:
        print("Ошибка: Введено не число. Пропускаем расчет неизвестного.")
        unknown_intensity = None
        conc_unknown = None

    # 4. Построение графика
    plt.figure(figsize=(9, 6))
    
    # Данные
    plt.scatter(concentration, intensity, color='blue', s=80, label='Экспериментальные данные', zorder=3)
    
    # Линия тренда
    x_fit = np.linspace(min(concentration), max(concentration), 100)
    y_fit = slope * x_fit + intercept
    plt.plot(x_fit, y_fit, color='red', linestyle='--', linewidth=2, 
             label=f'Линия тренда: $R^2$ = {r_value**2:.3f}')
    
    # Неизвестная точка
    if conc_unknown is not None and -100 < conc_unknown < max(concentration) * 2:
        plt.scatter(conc_unknown, unknown_intensity, color='green', marker='*', s=250, 
                    label=f'Неизвестный: {conc_unknown:.2f} мг/л', zorder=4)
        plt.axhline(y=unknown_intensity, color='green', linestyle=':', alpha=0.6)
        plt.axvline(x=conc_unknown, color='green', linestyle=':', alpha=0.6)

    plt.xlabel('Концентрация, C', fontsize=12)
    plt.ylabel('Интенсивность, I', fontsize=12)
    plt.title('Градуировочный график (Колориметрия)', fontsize=14)
    plt.grid(True, linestyle=':', alpha=0.7)
    plt.legend()
    plt.tight_layout()

    
    # Показать график на экране
    plt.show()

if __name__ == "__main__":
    main()
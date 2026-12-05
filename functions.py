import pandas as pd

def show_menu():
    print('Виберіть операцію:')
    print('1 - Створити експеримент')
    print('2 - Переглянути існуючи експерименти')
    print('3 - Створити план експерименту')
    print('4 - Переглянути існуючи плани')
    print('''5 - Розрахувати коефіцієнт Кохрена ''')
    print('''6 - Розрахувати коефіцієнти регресії''')
    print('7 - Паревірка якості прогнозування')
    print('8 - Здійснити прогнозування на основі плану')
    print('9 - Імпортувати експеримент з файла')
    print('10 - Вихід')

def input_experements():
    n_factors = int(input("Кількість факторів: "))
    n_experiments = 2 ** n_factors
    n_parallel = int(input("Кількість паралельних дослідів: "))

    factor_names = [f"x{i + 1}" for i in range(n_factors)]
    label_names = [f"y{i + 1}" for i in range(n_parallel)]

    X_data = []
    y_data = []

    print(f"\nВведіть {n_experiments} експкриментів.")
    print(f"Формат: {' '.join(factor_names)} {' '.join(label_names)}")

    for i in range(n_experiments):
        values = list(map(float, input(f"Експеримент {i + 1}: ").split()))

        if len(values) != n_factors + n_parallel:
            raise ValueError("Недопустима кількість значень")

        X_data.append(values[:n_factors])
        y_data.append(values[n_factors:])

    #DataFrames
    X_df = pd.DataFrame(X_data, columns=factor_names)
    y_df = pd.DataFrame(y_data, columns=label_names)

    return X_df, y_df

def input_experements_from_file(file_path):
    with open(file_path, "r") as file:
        lines = file.readlines()

    n_factors = int(lines[0].strip())
    n_parallel = int(lines[1].strip())

    n_experiments = 2 ** n_factors

    factor_names = [f"x{i + 1}" for i in range(n_factors)]
    label_names = [f"y{i + 1}" for i in range(n_parallel)]

    X_data = []
    y_data = []

    for i in range(n_experiments):
        values = list(map(float, lines[i + 2].split()))

        if len(values) != n_factors + n_parallel:
            raise ValueError(f"Недопустима кількість значень в експерименті {i + 1}")

        X_data.append(values[:n_factors])
        y_data.append(values[n_factors:])

    X_df = pd.DataFrame(X_data, columns=factor_names)
    y_df = pd.DataFrame(y_data, columns=label_names)

    return X_df, y_df



def input_combinations():
    combinations = []
    unique_combinations = set()

    print("Введіть комбінації факторів")
    print("Розділяйте індекси пробілами")
    print("Для завершення введіть 'stop'\n")

    while True:
        user_input = input("Комбінація: ").strip()

        if user_input.lower() == "stop":
            break

        try:
            combination = list(map(int, user_input.split()))
        except ValueError:
            print("Помилка! Введіть цілі числові індекси.")
            continue

        if not combination:
            print("Комбінація не може бути порожньою.")
            continue

        # Сортування індексів для перевірки унікальності
        combination_key = tuple(sorted(combination))

        if combination_key in unique_combinations:
            print("Така комбінація вже існує!")
            continue

        unique_combinations.add(combination_key)
        combinations.append(combination)

    return combinations


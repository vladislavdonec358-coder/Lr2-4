import pandas as pd
import functions as f
from math import sqrt
from scipy.stats import t

experements_initial = {}
experements_plans = {}
experements_coefficients = {}

quit = False

while not quit:
    keys = list(experements_initial.keys())
    f.show_menu()
    try:
        act = int(input('Операція: '))

        match act:
            case 1:

                name = keys[0] if len(keys) == 1 else input("Назва ряду: ")

                X, y = f.input_experements()
                name = input("Введіть назву есперименту: ")

                experements_initial[name] = (X, y)
                pass
            case 2:
                print("Існуючи експерименти: ")

                for name, (X, y) in experements_initial.items():
                    print(X)
                    print(y)
                    print("Назва: ", name)
                pass
            case 3:
                experement_name = input("Назва експерименту: ")

                X, y = experements_initial[experement_name]

                factors = {ind : factors for ind, factors in enumerate(X.columns)}

                print("Фактори: ")

                for ind, name in factors.items():
                    print(ind, " ", name)

                values = input("Фактори які використовуєм(номери через пробіл): ")
                useful_factors_ind = [float(val) for val in values.split(" ")]
                del values

                useful_factors = [factors[ind] for ind in useful_factors_ind]

                plan = X[[factors[ind] for ind in useful_factors_ind]]
                col_stats = plan.agg(['min', 'max'])

                for col in plan.columns:
                    plan[col] = plan[col].apply(
                        lambda val: 1 if val == col_stats[col]["max"]
                        else -1 if val == col_stats[col]["min"]
                        else 0
                    )

                combinations = f.input_combinations()

                for combination in combinations:
                    combination_name = "".join([factors[factor] + ' ' for factor in combination]) #!!!!!!!! 
                    plan[combination_name] = plan[factors[combination.pop()]]
                    for factor_ind in combination:
                        plan[combination_name] *= plan[factors[factor_ind]]

                plan["free coef"] = pd.Series(1,index=range(X.index.size))

                experements_plans[experement_name] = plan
                print(plan)
                pass
            case 4:
                print("Плани експериментів: ")
                for name, plan in experements_plans.items():
                    print(plan)
                    print("Назва: ", name)

                pass
            case 5:
                experement_name = input("Назва експерименту: ")
                X, y = None, None
                if experement_name in experements_initial.keys():
                    X, y = experements_initial[experement_name]
                else:
                    print(f"Експеримент {experement_name} не знайдено")
                    continue

                if y.columns.size < 2:
                    print("Неможливо розрахувати коефіціент Кохрена через відсутність паралельних дослідів")
                    continue
                
                row_s2 = y.var(axis=1,ddof=y.columns.size-1)
                col_s2 = ((y - y.mean(axis=0)) ** 2).sum()

                G = row_s2.max() / col_s2.sum()

                print("Коефіцієнт Кохрена: ", G)
                pass
            case 6:
                experement_name = input("Назва експерименту: ")
                X = y = plan = None
                if experement_name in experements_initial.keys() and experement_name in experements_plans.keys():
                    X, y = experements_initial[experement_name]
                    plan = experements_plans[experement_name]
                else:
                    print(f"План експерименту або сам експеримент {experement_name} не знайдено")
                    continue

                sv2 = None
                
                if y.columns.size < 2:
                    print("Неможливо розрахувати Sв через відсутність паралельних дослідів тому введіть його значення")
                    value = input("Значення Sв: ")
                    sv2 = float(value)
                else:
                    sv2 = y.var(axis=1, ddof=1).mean()

                mean = y.mean(axis=1)
                coefficients = plan.apply(lambda col: (col * mean).sum()/plan.index.size)
                sb = sqrt(sv2)/sqrt(plan.columns.size * y.columns.size)

                degrees_of_freedom = X.shape[0]
                alpha = 0.05

                t_table = {
                    df: t.ppf(1 - alpha / 2, df)
                    for df in range(1, 101)
                }

                if degrees_of_freedom in t_table:
                    t_critical = t_table[degrees_of_freedom]
                else:
                    t_critical = float(input(
                        f"Введіть табличне значення t для df = {degrees_of_freedom}: "
                    ))

                results = pd.DataFrame({
                    "coefficient": coefficients,
                    "t_value": coefficients.abs() / sb
                })

                results["significant"] = results["t_value"] > t_critical

                print(f"Табличне значення t: {t_critical:.3f}\n")
                print(results)

                experements_coefficients[experement_name] = results
                

            case 7:
                experement_name = input("Назва експерименту: ")
                X = y = plan = None
                if experement_name in experements_initial.keys() and experement_name in experements_plans.keys():
                    X, y = experements_initial[experement_name]
                    coefficients = experements_coefficients[experement_name]
                    plan = experements_plans[experement_name]
                else:
                    print(f"Експеримент {experement_name} не знайдено")
                    continue

                significant_coefficients = None

                if coefficients.t_value.isnull().any() or coefficients.significant.isnull().any():
                    print("У деяких або у всіх коефіціентів не розраховано значемість")
                    coefficients_dict = {}
                    for i, cof in enumerate(coefficients.index):
                        print(i,' ', cof)
                        coefficients_dict[i] = cof

                    values = input("Введіть які коефіцієнти використовувати в рівнянні(номери через пробіл): ")
                    selected_indices = [int(val) for val in values.split(" ")]
                    del values
                    
                    significant_coefficients = coefficients["coefficient"][[coefficients_dict[ind] for ind in significant_coefficients]]
                else:
                    significant_coefficients = coefficients["coefficient"][coefficients["significant"]]

                sv2 = None

                if y.columns.size < 2:
                    print("Неможливо розрахувати Sв через відсутність паралельних дослідів тому введіть його значення")
                    value = input("Значення Sв: ")
                    sv2 = float(value)
                else:
                    sv2 = y.var(axis=1, ddof=1).mean()

                predicted = plan.apply(lambda row: (row * significant_coefficients).sum(), axis=1)
                real = y.mean(axis=1)
                f_ad = len(y) - significant_coefficients.size  # 16 - 3 = 13
                so2 = ((real - predicted) ** 2).sum() / f_ad
                F = so2/sv2
                print(f"Критерій Фішера: {F}")

            case 8:
                experement_name = input("Назва експерименту: ")
                X = y = plan = None
                if experement_name in experements_initial.keys() and experement_name in experements_plans.keys():
                    X, y = experements_initial[experement_name]
                    coefficients = experements_coefficients[experement_name]
                    plan = experements_plans[experement_name]
                else:
                    print(f"Експеримент {experement_name} не знайдено")
                    continue

                significant_coefficients = None

                if coefficients.t_value.isnull().any() or coefficients.significant.isnull().any():
                    print("У деяких або у всіх коефіціентів не розраховано значемість")
                    coefficients_dict = {}
                    for i, cof in enumerate(coefficients.index):
                        print(i,' ', cof)
                        coefficients_dict[i] = cof

                    values = input("Введіть які коефіцієнти використовувати в рівнянні(номери через пробіл): ")
                    selected_indices = [int(val) for val in values.split(" ")]
                    del values
                    
                    significant_coefficients = coefficients["coefficient"][[coefficients_dict[ind] for ind in significant_coefficients]]
                else:
                    significant_coefficients = coefficients["coefficient"][coefficients["significant"]]
               
                predicted = plan.apply(lambda row: (row * significant_coefficients).sum(), axis=1)
                real = y.mean(axis=1)

                print("Справжні значення: ")
                print(real)
                print("Спрогнозовані: ")
                print(predicted)
                print("Середня помилка: ", (predicted - real).abs().sum()/predicted.size)

        
            case 9:
                name = input("Введіть назву есперименту: ")
                file = input("Введіть назву файлу: ")
                X, y = f.input_experements_from_file(file)

                experements_initial[name] = (X, y)
                print(X,'\n', y)
            case 10:
                desition = input("Вийти?(Y\\N)")
                if desition == 'Y':
                    quit = True
    except Exception as e:
        print(e)

    
        



        


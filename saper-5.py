'''Сапёр (минирование и разминирование)
    + tkinter + log-файл.'''
import random, tkinter, time

# ======================================================

class Cell():
    '''Ячейка минного поля.'''
    color_list = ['grey', 'lightgrey', 'blue', 'green', 
        'yellow', 'red', 'sienna', 'peru', 'lime', 'indigo']
    maximum_screen_width  = 1920
    maximum_screen_height = 1080
    cell_size = 0   # В начале неизвестна, расчитывается

    def __init__(self, button, row, column) -> None:
        self.button = button
        self.open = False
        self.mine = False
        self.flag = False
        self.image = '~'
        self.signal = 0
        self.row = row
        self.column = column
        self.color = Cell.color_list[0]

    def __str__(self) -> str:
        return '('+str(self.row)+','+str(self.column)+')'
    
    def set_signal(self, signal):
        '''Устанавливаем сигнал для мино искателя'''
        global protocol, window
        self.signal = signal
        self.color = Cell.color_list[signal + 2]
        if signal == 0:
            self.button['text'] = ' '
        else:
            self.button['text'] = str(signal)
        self.button['color'] = self.color

    def button_press(self):
        global protocol, window
        button = self.button
        print('Нажата кнопка --> (', self.row, ',', self.column, ')')
        protocol.write('Нажата кнопка --> (' + str(self.row) + ',' + 
            str(self.column) + ')\n')

    def set_mine(self):
        '''Минируем ячейку'''
        global protocol, window
        self.mine = True
        # Протоколируем
        protocol.write('Ячейка ' + str(self)+' заминирована.\n')
        # Отображаем на экране
        self.image = '*'
        self.button['text'] = self.image
        window.update()

# ======================================================

class Point():
    '''Координаты ячейки на минном поле, необходимо 
        для промежуточного хранения координат'''
    def __init__(self, x, y) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return '('+str(self.x)+','+str(self.y)+')'

# ======================================================

def global_button_press():
    '''Обработка нажатия кнопки'''
    print('Ого! нажали кнопку!')
    return None

# ======================================================

def create_minefield(width, height):
    '''Создаём заготовку для минного поля.
        Получаем ширину и высоту (в ячейках).
        Возвращаем матрицу ячеек(Cell - пустое минное поле).'''
    global protocol, window

    # 0.Расчитываем параметры ячеек и окна
    # Отступ формы от границ экрана (для красоты) 
    #   и мне так удобно, на моём экране
    margin_left = 300
    margin_top = 100

    # ширина рамки (отступ содержимого внутри формы, для красоты) 
    padding_width = 20

    # Расчёт размера ячейки (для красоты и удобства)
    max_cell_size_on_width = int((Cell.maximum_screen_width * .8 - 
        padding_width)/ width)
    max_cell_size_on_height = int((Cell.maximum_screen_height * .8 - 
        padding_width ) / height)
    preliminary_cell_size = min(max_cell_size_on_height, max_cell_size_on_width, 30)
    Cell.cell_size = max(preliminary_cell_size, 10)

    # Расчёт реальных размеров окна
    window_width = Cell.cell_size * width + 2 * padding_width
    window_height = Cell.cell_size * height + 2 * padding_width

    print('Сдвиг окна от левого края экрана =', margin_left,
        '\nСдвиг окна от верхнего края экрана =', margin_top,
        '\nСдвиг ячеек от края окна (сверху и слева) =', padding_width, 
        '\nРазмер ячейки минного поля =', Cell.cell_size, 
        '\nШирина окна =', window_width, ', высота окна =', window_height, '')
    window_geometry = str(window_width) + 'x' + str(window_height) + \
        '+' + str(margin_left) + '+' + str(margin_top) 
    print('Итого строка геометрии окна -->', window_geometry)
    protocol.write('Строка геометрии окна -->' + window_geometry + '\n')

    # 1.Устанавливаем название окна и его габариты (отображается)
    window.title('Сапёр + tkinter')
    window.geometry(window_geometry)
    window.resizable(False, False)  # запрет на изменение размеров

    # 2.Создаём и расставляем ячейки внутри окна 
    minefield = []
    for row in range(height):
        minefield.append([])
        for column in range(width):
            center_x = int(padding_width + Cell.cell_size / 2 + 
                Cell.cell_size * column)
            center_y = int(padding_width + Cell.cell_size / 2 + 
                Cell.cell_size * row)
            button = tkinter.Label(window, text= '~')
            button.place(width=Cell.cell_size, height=Cell.cell_size, 
                x=center_x, y=center_y, anchor='center')
            minefield[row].append(Cell(button, row, column))

    protocol.write('Заготовка минного поля создана.\n')
    print('Заготовка минного поля создана.')
    return minefield

# ======================================================

def defining_cell_environment(minefield, central_point):
    '''Определяем окружение ячейки. Получаем матрицу 
        ячеек(Cell) и координаты центральной точки(Point).
        Возвращаем список точек(Point).'''
    
    # 0.Определяем параметры системы
    height = len(minefield)
    width = len(minefield[0])

    # 1.Определяем границы поиска по ширине
    x_min = central_point.x - 1
    x_max = central_point.x + 1
    if x_min < 0:
        x_min = 0
    if x_max == width:
        x_max = width - 1

    # 2.Определяем границы поиска по высоте
    y_min = central_point.y - 1
    y_max = central_point.y + 1
    if y_min < 0:
        y_min = 0
    if y_max == height:
        y_max = height - 1

    points = []
    # 3.Перебираем ячейки
    for x in range(x_min, (x_max + 1)):
        for y in range(y_min, (y_max + 1)):
            # 4.Исключаем центральную точку
            if not (x == central_point.x) or not (y == central_point.y):
                # 5.Пополняем список окружения
                points.append(Point(x, y))

    # 6.Протоколируем
    print('Ячейку', central_point, 'окружают', 
        len(points), 'точек.')
    protocol.write('Ячейку '+str(central_point)+' окружают '+str(len(points))+' точек.\n')
    
    return points

# ======================================================

def setting_mines(minefield, number_mines):
    '''Устанавливаем мины на минном поле.
        Получаем матрицу ячеек(Cell) и число мин.
        Ничего не возвращаем.'''
    global protocol, window

    # 0.Определяем параметры системы
    height = len(minefield)
    width = len(minefield[0])

    # 1.Расставляем мины
    remains_mines = number_mines
    while remains_mines > 0:
        # Определяем координаты для установки мины
        y = random.randint(0, (height - 1))
        x = random.randint(0, (width - 1))

        # Проверяем возможность минирования
        cell = minefield[y][x]
        if not cell.mine:
            # Здесь пока нет мины. Минируем.
            cell.set_mine()
            remains_mines -= 1
        else:
            # Здесь уже стоит мина, повторное минирование не возможно
            pass

    print('Все мины установлены.')
    protocol.write('Все мины установлены.\n')
    # Задержим алгоритм для лучшего отображения
    # time.sleep(2000) - не работает!!!
    return None

# ======================================================

def calculating_signal_for_mine_detector(minefield):
    '''Рассчитываем сигнал для миноискателя.
        Получаем матрицу ячеек(Cell).
        Ничего не возвращаем.'''
    global protocol, window

    # 0.Определяем параметры системы
    height = len(minefield)
    width = len(minefield[0])

    # 1.Перебираем все ячейки
    for y in range(height):
        for x in range(width):
            # 2.Определяем окружение ячейки
            central_point = Point(x, y)
            points = defining_cell_environment(minefield, central_point)
            
            # 3.Перебираем ячейки окружения
            total_mines = 0
            for index in range(len(points)):

                # 4.Подсчитываем сигнал для миноискателя
                row = points[index].y
                column = points[index].x
                if minefield[row][column].mine:
                    total_mines += 1

            # 5.Устанавливаем сигнал для миноискателя
            minefield[y][x].set_signal(total_mines)

    # 6.Протоколируем
    print('Все сигналы для миноискателя расчитаны и установлены.')
    protocol.write('Все сигналы для миноискателя расчитаны и установлены.\n')        
    return None

# ======================================================

def mining_minefield(minefield, number_mines):
    '''Подготовка минного поля: установка мин, расчет
        сигнала для миноискателя, маскировка ячеек.
        Получаем матрицу ячеек (пустое минное поле) и
        количество мин. В процессе ведём протокол событий,
        изменяем форму на экране. Ничего не возвращаем.'''
    global protocol, window

    # 0.Определяем параметры системы
    height = len(minefield)
    width = len(minefield[0])

    # 1.Расставляем мины
    setting_mines(minefield, number_mines)

    # 2.Рассчитываем сигнал для миноискателя
    calculating_signal_for_mine_detector(minefield)

    # 3.Маскируем минное поле


    print('Закончили подготовку минного поля.')
    protocol.write('Закончили подготовку минного поля.\n')
    return None

# ======================================================

def main():
    '''Организация алгоритма'''
    global protocol, window # log-файл, окно tkinter

    # 0.Задаём начальные константы
    file_protocol_name = 'protocol.txt'
    width = 6
    height = 5
    density_mining = .15

    # 1.Задаём файл протокола
    with open(file_protocol_name, 'w', encoding='utf-8') as protocol:
        protocol.write('Начали работать --> ' + time.ctime() + '\n')
        protocol.write('Параметры минного поля: ширина = ' + \
            str(width) + ', высота = ' + str(height) + ' ячеек.\n')
        print('Параметры минного поля: ширина =', width, 
            'высота =', height, 'ячеек.')

        # 2.Создаём графическое окно и пустое минное поле
        window = tkinter.Tk()
        minefield = create_minefield(width, height)

        # 3.Минируем поле и расчитываем сигналы для миноискателя
        number_mines = int(width * height * density_mining)
        mining_minefield(minefield, number_mines)

        # 4.Разминируем поле

        window.mainloop()
    
    print('Работа окончена.')
    return None

# ======================================================

main() 

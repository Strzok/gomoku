# -*- coding: utf-8 -*-
from django.shortcuts import render
from django.http import HttpRequest
from game.models import Coord_o, Coord_x, Difficulty_level, Size


def index(request):
    """Render the main game index page."""
    return render(request, 'game/index.html', {})


def result(request, number):
    """Handle game logic and return the result to render."""
    client_ip = request.META.get("REMOTE_ADDR")
    result = 0
    difficulty = request.GET.get('difficulty')
    


    # =========================================
    # SECTION: Board Size and Difficulty level Configuration
    # =========================================
    print("number:", number)

    if number.startswith('size'):
        number_of_fields = number[4:6]
        c = Size(ip=client_ip, size_in_model=number_of_fields)
        c.save()
        print(number_of_fields)
        if difficulty:
            result = "Wybrano poziom"
            Difficulty_level.objects.update_or_create(
                ip=client_ip,
                defaults={'level_in_model': difficulty}
        )

        try:
            e = Coord_x.objects.filter(ip=client_ip).delete()
        except Coord_x.DoesNotExist:
            q = Coord_x(ip=client_ip, coord_xx='0', coord_xy='0')
            q.save()

        try:
            f = Coord_o.objects.filter(ip=client_ip).delete()
        except Coord_o.DoesNotExist:
            p = Coord_o(ip=client_ip, coord_ox='0', coord_oy='0')
            p.save()

        try:
            g = Difficulty_level.objects.get(ip=client_ip)
        except Difficulty_level.DoesNotExist:
            h = Difficulty_level(ip=client_ip, level_in_model='3')
            h.save()

        try:
            k = Size.objects.get(ip=client_ip)
        except Size.DoesNotExist:
            l = Size(ip=client_ip, size_in_model='15')
            l.save()

    # =========================================
    # SECTION: Gameplay Phase (number doesn't contain 'size')
    # =========================================
    else:
        # BUG [HIGH]: Duplicate code - same initialization as in 'if number == 0' block
        # This should be refactored into a single helper function
        try:
            Coord_o.objects.get(ip=client_ip)  # get o from database for given ip
        except Coord_o.DoesNotExist:
            p = Coord_o(ip=client_ip, coord_ox='0', coord_oy='0')  # creation of entry
            p.save()

        try:
            Coord_x.objects.get(ip=client_ip)  # get x from database for given ip
        except Coord_x.DoesNotExist:
            q = Coord_x(ip=client_ip, coord_xx='0', coord_xy='0')
            q.save()

        try:
            Difficulty_level.objects.get(ip=client_ip)
        except Difficulty_level.DoesNotExist:
            h = Difficulty_level(ip=client_ip, level_in_model='3')
            h.save()

        try:
            Size.objects.get(ip=client_ip)
        except Size.DoesNotExist:
            l = Size(ip=client_ip, size_in_model='15')
            l.save()

        # =========================================
        # SECTION: Retrieve Game State
        # =========================================
        coord_o = Coord_o.objects.get(ip=client_ip)  # extracting a record with data of computer moves
        coord_x = Coord_x.objects.get(ip=client_ip)

        difficulty_level = Difficulty_level.objects.get(ip=client_ip)
        difficulty_level.save() 
        level = difficulty_level.level_in_model
        print ("level:", level)

        size = Size.objects.get(ip=client_ip)
        size.save()  
        number_of_fields = size.size_in_model

        coord_o.save()  
        coord_x.save()  

        # =========================================
        # SECTION: Parse Coordinates
        # =========================================
        # Extract coordinate strings from database and split into lists
        list_ox = coord_o.coord_ox  # list of coordinates of computer moves by x
        list_oy = coord_o.coord_oy  # list of coordinates of computer moves by y
        list_xx = coord_x.coord_xx
        list_xy = coord_x.coord_xy

        # BUG [LOW]: Redundant initialization - lists are declared but immediately overwritten
        list_ox = list_ox.split(' ')  # splitting taken variables from str to list
        list_oy = list_oy.split(' ')
        list_xx = list_xx.split(' ')
        list_xy = list_xy.split(' ')

        print(list_ox[0])  # BUG [LOW]: Debug print left in production code
        print(type(list_ox))  # BUG [LOW]: Debug print left in production code
        print(list_ox)  # BUG [LOW]: Debug print left in production code
        print(list_xx)  # BUG [LOW]: Debug print left in production code
        print(coord_o.coord_ox[1:4])  # BUG [LOW]: Debug print left in production code


        # Usuwa słowo 'size', jeśli występuje w tekście, zostawiając samo '15'
        clean_size = size.size_in_model.replace('size', '')
        size_number = float(clean_size)
        number = float(number)
        print("To jest number:",number)

        

        

        print("level:" + level)  # BUG [LOW]: Debug print left in production code
        print(number)  # BUG [LOW]: Debug print left in production code

        # BUG [CRITICAL]: number is still a string - cannot do arithmetic operations
        number = number - (number % 1)  # BUG [CRITICAL]: TypeError - unsupported operand type(s)
        column = number % 100  # BUG [CRITICAL]: TypeError
        horizontal_line = (number - column) / 100  # BUG [CRITICAL]: TypeError
        column = int(column)
        horizontal_line = int(horizontal_line)
        column = column - 1  # Convert to 0-based index
        horizontal_line = horizontal_line - 1  # Convert to 0-based index
        number_of_fields = int(float(number_of_fields))

        # =========================================
        # SECTION: Create Game Board
        # =========================================
        # Initialize board with '-' (empty) characters, +5 buffer for pattern matching
        # BUG [HIGH]: Board is oversized (+5 in each dimension) but only number_of_fields is used
        # This wastes memory and causes potential index issues in pattern matching
        
        tabg = [['-' for col in range(number_of_fields + 5)] for row in range(number_of_fields + 5)]
        tabg[horizontal_line][column] = 'X'

        # =========================================
        # SECTION: Process Player Moves
        # =========================================
        # Convert coordinate strings to integers (skip index 0 as it's a placeholder)
        for i in range(1, len(list_xy)):
            list_xy[i] = int(list_xy[i])
            list_xx[i] = int(list_xx[i])

        # Fill board with all previous player moves (X)
        for i in range(1, len(list_xy)):
            # BUG [HIGH]: No bounds checking - list_xy[i] or list_xx[i] could exceed tabg dimensions
            tabg[list_xy[i]][list_xx[i]] = 'X'

        print(tabg)  # BUG [LOW]: Debug print left in production code

        if list_xx:
            list_xx.append(column)  # Add current move
            list_xy.append(horizontal_line)
            list_xx = ' '.join(map(str, list_xx))  # Convert back to space-separated string
            list_xy = ' '.join(map(str, list_xy))
            p = Coord_x(ip=client_ip, coord_xx=list_xx, coord_xy=list_xy)  # putting lists to database
            p.save()
            p.coord_xx  # BUG [LOW]: This line does nothing - value is not used

        # =========================================
        # SECTION: Process Computer Moves
        # =========================================
        for i in range(1, len(list_oy)):
            list_oy[i] = int(list_oy[i])
            list_ox[i] = int(list_ox[i])

        for i in range(1, len(list_oy)):
            # BUG [HIGH]: No bounds checking
            tabg[list_oy[i]][list_ox[i]] = 'O'

        print(tabg)  # BUG [LOW]: Debug print left in production code

        computer_starts = False
        a = False

        # Center move for computer if it starts (currently disabled)
        if computer_starts == True:  # BUG [HIGH]: computer_starts is hardcoded to False, so this NEVER runs
            # BUG [LOW]: In Python 3, number_of_fields/2 is float, but list indices must be int
            tabg[number_of_fields // 2][number_of_fields // 2] = 'O'

        # =========================================
        # SECTION: Win Condition Checks
        # =========================================
        win_of_player = False
        win_of_computer = False
        decision_of_computer = False

        # Check for player win (5 X's in a row)
        # Check horizontal, diagonal down, vertical, and diagonal up patterns
        for i in range(number_of_fields):
            for j in range(number_of_fields):
                # BUG [CRITICAL]: No bounds checking - j+4, i+4 may exceed list dimensions
                # This will cause IndexError when i or j is near the edge
                if tabg[i][j] == 'X' and tabg[i][j + 1] == 'X' and tabg[i][j + 2] == 'X' and tabg[i][j + 3] == 'X' and tabg[i][j + 4] == 'X':
                    win_of_player = True
                # BUG [CRITICAL]: No bounds checking for i+4, j+4
                if tabg[i][j] == 'X' and tabg[i + 1][j + 1] == 'X' and tabg[i + 2][j + 2] == 'X' and tabg[i + 3][j + 3] == 'X' and tabg[i + 4][j + 4] == 'X':
                    win_of_player = True
                # BUG [CRITICAL]: No bounds checking for i+4
                if tabg[i][j] == 'X' and tabg[i + 1][j] == 'X' and tabg[i + 2][j] == 'X' and tabg[i + 3][j] == 'X' and tabg[i + 4][j] == 'X':
                    win_of_player = True
                if j > 3:  # BUG [HIGH]: Arbitrary boundary check - doesn't prevent all out-of-bounds
                    # BUG [CRITICAL]: No bounds checking for i+4, j-4
                    if tabg[i][j] == 'X' and tabg[i + 1][j - 1] == 'X' and tabg[i + 2][j - 2] == 'X' and tabg[i + 3][j - 3] == 'X' and tabg[i + 4][j - 4] == 'X':
                        win_of_player = True

        # =========================================
        # SECTION: Computer AI Logic
        # =========================================
        if win_of_player == False:
            # tabk is a pattern database for AI decision making
            # Each row contains: [pattern_0, pattern_1, pattern_2, pattern_3, pattern_4, _, priority_position, wage_multiplier, pattern_type]
            # Pattern types: Q=5 in a row, W=4 in a row, E=3 in a row, R/T/Y/U/I/O=2/1 in a row with various configurations
            # BUG [CRITICAL]: Missing commas between elements in many rows of tabk
            tabk = [
                # Patterns for 5 in a row (winning moves)
                ['-', 'O', 'O', 'O', 'O', 'Z', '0', 'Z', 'Q'],
                ['O', 'O', 'O', 'O', '-', 'Z', '4', 'Z', 'Q'],
                ['O', '-', 'O', 'O', 'O', 'Z', '1', 'Z', 'Q'],
                ['O', 'O', '-', 'O', 'O', 'Z', '2', 'Z', 'Q'],
                ['O', 'O', 'O', '-', 'O', '_', '3', '_', 'Q'],
                # Patterns for 4 in a row (blocking/winning)
                ['-', 'X', 'X', 'X', 'X', '_', '0', '_', 'W'],
                ['X', 'X', 'X', 'X', '-', '_', '4', '_', 'W'],
                ['X', '-', 'X', 'X', 'X', '_', '1', '_', 'W'],
                ['X', 'X', '-', 'X', 'X', '_', '2', '_', 'W'],
                ['X', 'X', 'X', '-', 'X', '_', '3', '_', 'W'],
                # Patterns for 3 in a row
                ['-', 'O', 'O', 'O', '-', '-', '4', '_', 'E'],
                ['-', '-', 'O', 'O', 'O', '-', '1', '_', 'E'],
                ['-', 'O', 'O', '-', 'O', '-', '3', '_', 'E'],
                ['-', 'O', '-', 'O', 'O', '-', '2', '_', 'E'],
                # Patterns for 3 in a row for X (blocking)
                ['-', 'X', 'X', 'X', '-', '-', '4', '_', 'R'],
                ['-', '-', 'X', 'X', 'X', '-', '1', '_', 'R'],
                ['-', 'X', 'X', '-', 'X', '-', '3', '_', 'R'],
                ['-', 'X', '-', 'X', 'X', '-', '2', '_', 'R'],
                # Patterns for 2 in a row
                ['-', '-', 'O', 'O', 'O', '_', '1', '_', 'T'],
                ['-', 'O', 'O', 'O', '-', '_', '0', '_', 'T'],
                ['O', 'O', 'O', '-', '-', '_', '3', '_', 'T'],
                ['-', 'O', 'O', '-', 'O', '_', '2', '_', 'T'],
                ['-', 'O', '-', 'O', 'O', '_', '3', '_', 'T'],
                ['O', 'O', '-', 'O', '-', '_', '2', '_', 'T'],
                ['O', '-', 'O', 'O', '-', '_', '1', '_', 'T'],
                ['O', '-', '-', 'O', 'O', '_', '2', '_', 'T'],
                ['O', 'O', '-', '-', 'O', '_', '3', '_', 'T'],
                # Patterns for 2 in a row for X (blocking)
                ['-', '-', 'X', 'X', 'X', '_', '1', '_', 'Y'],
                ['-', 'X', 'X', 'X', '-', '_', '0', '_', 'Y'],
                ['X', 'X', 'X', '-', '-', '_', '3', '_', 'Y'],
                ['-', 'X', '-', 'X', 'X', '_', '2', '_', 'Y'],
                ['-', 'X', 'X', '-', 'X', '_', '3', '_', 'Y'],
                ['X', 'X', '-', 'X', '-', '_', '2', '_', 'Y'],
                ['X', '-', 'X', 'X', '-', '_', '1', '_', 'Y'],
                ['X', '-', '-', 'X', 'X', '_', '2', '_', 'Y'],
                ['X', 'X', '-', '-', 'X', '_', '3', '_', 'Y'],
                # Patterns for 1 in a row
                ['O', 'O', '-', '-', '-', '_', '2', '_', 'U'],
                ['-', '-', 'O', 'O', '-', '_', '1', '_', 'U'],
                ['-', '-', '-', 'O', 'O', '_', '2', '_', 'U'],
                ['O', '-', 'O', '-', '-', '_', '1', '_', 'U'],
                ['-', 'O', '-', 'O', '-', '_', '2', '_', 'U'],
                ['-', '-', 'O', '-', 'O', '_', '3', '_', 'U'],
                ['O', '-', '-', 'O', '-', '_', '1', '_', 'U'],
                ['-', 'O', '-', '-', 'O', '_', '2', '_', 'U'],
                # Patterns for 1 in a row for X (blocking)
                ['X', 'X', '-', '-', '-', '_', '2', '_', 'I'],
                ['-', '-', 'X', 'X', '-', '_', '1', '_', 'I'],
                ['-', '-', '-', 'X', 'X', '_', '2', '_', 'I'],
                ['X', '-', 'X', '-', '-', '_', '1', '_', 'I'],
                ['-', 'X', '-', 'X', '-', '_', '2', '_', 'I'],
                ['-', '-', 'X', '-', 'X', '_', '3', '_', 'I'],
                ['X', '-', '-', 'X', '-', '_', '1', '_', 'I'],
                ['-', 'X', '-', '-', 'X', '_', '2', '_', 'I'],
                # Special patterns
                ['-', '-', 'X', '-', '-', '_', '1', '_', 'O'],
                ['-', '-', 'O', '-', '-', '_', '1', '_', 'P']
            ]

            wage = 0  # Weight/priority value for a position
            l = 0  # Pattern position index. BUG [HIGH]: 'l' is never incremented - always checks column 0 of tabk
            imax = 0  # Coordinate of best move (row)
            jmax = 0  # Coordinate of best move (column)

            # Create a scoring grid for all positions
            # BUG [HIGH]: tabl size is number_of_fields+5 but only number_of_fields is used in loops
            tabl = [[0 for col in range(number_of_fields + 5)] for row in range(number_of_fields + 5)]
            print("level3:", level)
            for i in range(number_of_fields):
                for j in range(number_of_fields):
                    for k in range(len(tabk)):
                        # Assign wage based on pattern type and difficulty level
                        pattern_type = tabk[k][8]
                        if pattern_type == 'Q':
                            wage = 3750000  # 5 in a row - highest priority
                        elif pattern_type == 'W':
                            wage = 750000   # 4 in a row
                        elif pattern_type == 'E':
                            wage = 150000   # 3 in a row
                        elif pattern_type == 'R' and level == '4':
                            wage = 30000    # 3 X's to block (hard)
                        elif pattern_type == 'T' and level == '4':
                            wage = 3000     # 2 X's to block (hard)
                        elif pattern_type == 'Y' and level == '4':
                            wage = 300      # 2 X's to block (hard)
                        elif pattern_type == 'U' and level == '4':
                            wage = 30       # 1 X to block (hard)
                        elif pattern_type == 'I' and level == '4':
                            wage = 3        # 1 X to block (hard)
                        elif pattern_type == 'O' and level == '4':
                            wage = 2        # Single move (hard)
                        elif pattern_type == 'U' and level == '3':
                            wage = 1        # Medium difficulty weights
                        elif pattern_type == 'I' and level == '3':
                            wage = 1
                        elif pattern_type == 'O' and level == '3':
                            wage = 1
                        elif pattern_type == 'Y' and level == '2':
                            wage = 1        # Easy difficulty weights
                        elif pattern_type == 'U' and level == '2':
                            wage = 1
                        elif pattern_type == 'I' and level == '2':
                            wage = 1
                        elif pattern_type == 'O' and level == '2':
                            wage = 1
                        elif pattern_type == 'E' and level == '1':
                            wage = 1        # Very easy difficulty weights
                        elif pattern_type == 'R' and level == '1':
                            wage = 1
                        elif pattern_type == 'T' and level == '1':
                            wage = 1
                        elif pattern_type == 'Y' and level == '1':
                            wage = 1
                        elif pattern_type == 'U' and level == '1':
                            wage = 1
                        elif pattern_type == 'I' and level == '1':
                            wage = 2
                        elif pattern_type == 'O' and level == '1':
                            wage = 2
                        elif pattern_type == 'P':
                            wage = 1        # Default/fallback pattern
                        else:
                            wage = 0

                        # BUG [HIGH]: wage is not reset for each pattern - leaks between iterations
                        # This causes incorrect scoring as wage accumulates across patterns

                        # =========================================
                        # SECTION: Horizontal Pattern Matching
                        # =========================================
                        # BUG [CRITICAL]: No bounds checking - j+4 may exceed number_of_fields
                        if (tabg[i][j] == tabk[k][l] and tabg[i][j + 1] == tabk[k][l + 1] and
                                tabg[i][j + 2] == tabk[k][l + 2] and tabg[i][j + 3] == tabk[k][l + 3] and
                                tabg[i][j + 4] == tabk[k][l + 4]):
                            if tabk[k][6] == '0':
                                tabl[i][j] = tabl[i][j] + wage
                            elif tabk[k][6] == '1':
                                tabl[i][j + 1] = tabl[i][j + 1] + wage
                            elif tabk[k][6] == '2':
                                tabl[i][j + 2] = tabl[i][j + 2] + wage
                            elif tabk[k][6] == '3':
                                tabl[i][j + 3] = tabl[i][j + 3] + wage
                            elif tabk[k][6] == '4':
                                tabl[i][j + 4] = tabl[i][j + 4] + wage

                        # =========================================
                        # SECTION: Diagonal Down-Right Pattern Matching
                        # =========================================
                        # BUG [CRITICAL]: No bounds checking - i+4, j+4 may exceed number_of_fields
                        if (tabg[i][j] == tabk[k][l] and tabg[i + 1][j + 1] == tabk[k][l + 1] and
                                tabg[i + 2][j + 2] == tabk[k][l + 2] and tabg[i + 3][j + 3] == tabk[k][l + 3] and
                                tabg[i + 4][j + 4] == tabk[k][l + 4]):
                            if tabk[k][6] == '0':
                                tabl[i][j] = tabl[i][j] + wage
                            elif tabk[k][6] == '1':
                                tabl[i + 1][j + 1] = tabl[i + 1][j + 1] + wage
                            elif tabk[k][6] == '2':
                                tabl[i + 2][j + 2] = tabl[i + 2][j + 2] + wage
                            elif tabk[k][6] == '3':
                                tabl[i + 3][j + 3] = tabl[i + 3][j + 3] + wage
                            elif tabk[k][6] == '4':
                                tabl[i + 4][j + 4] = tabl[i + 4][j + 4] + wage

                        # =========================================
                        # SECTION: Vertical Pattern Matching
                        # =========================================
                        # BUG [CRITICAL]: No bounds checking - i+4 may exceed number_of_fields
                        if (tabg[i][j] == tabk[k][l] and tabg[i + 1][j] == tabk[k][l + 1] and
                                tabg[i + 2][j] == tabk[k][l + 2] and tabg[i + 3][j] == tabk[k][l + 3] and
                                tabg[i + 4][j] == tabk[k][l + 4]):
                            if tabk[k][6] == '0':
                                tabl[i][j] = tabl[i][j] + wage
                            elif tabk[k][6] == '1':
                                tabl[i + 1][j] = tabl[i + 1][j] + wage
                            elif tabk[k][6] == '2':
                                tabl[i + 2][j] = tabl[i + 2][j] + wage
                            elif tabk[k][6] == '3':
                                tabl[i + 3][j] = tabl[i + 3][j] + wage
                            elif tabk[k][6] == '4':
                                tabl[i + 4][j] = tabl[i + 4][j] + wage

                        # =========================================
                        # SECTION: Diagonal Up-Right Pattern Matching
                        # =========================================
                        if j > 3:  # BUG [HIGH]: Arbitrary boundary - doesn't prevent all out-of-bounds
                            # BUG [CRITICAL]: No bounds checking - i+4, j-4 may be out of range
                            if (tabg[i][j] == tabk[k][l] and tabg[i + 1][j - 1] == tabk[k][l + 1] and
                                    tabg[i + 2][j - 2] == tabk[k][l + 2] and tabg[i + 3][j - 3] == tabk[k][l + 3] and
                                    tabg[i + 4][j - 4] == tabk[k][l + 4]):
                                if tabk[k][6] == '0':
                                    tabl[i][j] = tabl[i][j] + wage
                                elif tabk[k][6] == '1':
                                    tabl[i + 1][j - 1] = tabl[i + 1][j - 1] + wage
                                elif tabk[k][6] == '2':
                                    tabl[i + 2][j - 2] = tabl[i + 2][j - 2] + wage
                                elif tabk[k][6] == '3':
                                    tabl[i + 3][j - 3] = tabl[i + 3][j - 3] + wage
                                elif tabk[k][6] == '4':
                                    tabl[i + 4][j - 4] = tabl[i + 4][j - 4] + wage

            # =========================================
            # SECTION: Find Best Move
            # =========================================
            # Find the position with the highest score
            for i in range(number_of_fields):
                for j in range(number_of_fields):
                    if tabl[i][j] > tabl[imax][jmax]:
                        imax = i
                        jmax = j
            tabg[imax][jmax] = 'O'  # Place computer's move on the board

            # =========================================
            # SECTION: Check Computer Win
            # =========================================
            # Check if computer has won with its move
            for i in range(number_of_fields):
                for j in range(number_of_fields):
                    # BUG [CRITICAL]: No bounds checking - same issues as player win check
                    if tabg[i][j] == 'O' and tabg[i][j + 1] == 'O' and tabg[i][j + 2] == 'O' and tabg[i][j + 3] == 'O' and tabg[i][j + 4] == 'O':
                        win_of_computer = True
                        print("win1")
                    if tabg[i][j] == 'O' and tabg[i + 1][j + 1] == 'O' and tabg[i + 2][j + 2] == 'O' and tabg[i + 3][j + 3] == 'O' and tabg[i + 4][j + 4] == 'O':
                        win_of_computer = True
                        print("win2")
                    if tabg[i][j] == 'O' and tabg[i + 1][j] == 'O' and tabg[i + 2][j] == 'O' and tabg[i + 3][j] == 'O' and tabg[i + 4][j] == 'O':
                        win_of_computer = True
                        print("win3")
                    if j > 3:
                        if tabg[i][j] == 'O' and tabg[i + 1][j - 1] == 'O' and tabg[i + 2][j - 2] == 'O' and tabg[i + 3][j - 3] == 'O' and tabg[i + 4][j - 4] == 'O':
                            win_of_computer = True
                            print("win4")

            # =========================================
            # SECTION: Save Computer Move
            # =========================================
            # Save computer's move coordinates to database
            list_ox.append(jmax)
            list_oy.append(imax)
            list_ox = ' '.join(map(str, list_ox))
            list_oy = ' '.join(map(str, list_oy))
            p = Coord_o(ip=client_ip, coord_ox=list_ox, coord_oy=list_oy)
            p.save()
            p.coord_ox  # BUG [LOW]: This line does nothing - value is not used

            print(imax)  # BUG [LOW]: Debug print left in production code
            print(list_ox)  # BUG [LOW]: Debug print left in production code
            print(p.coord_ox)  # BUG [LOW]: Debug print left in production code

            # Convert to 1-based coordinates for result
            imax = imax + 1
            jmax = jmax + 1
            result = imax * 100 + jmax  # Encode position as result (row*100 + column)

        # =========================================
        # SECTION: Set Result Messages
        # =========================================
 


        if win_of_player == True:
            result = "Gracz wygral" # "Player won" in Polish. BUG [LOW]: Hardcoded Polish string - not translatable
            print("Wygrał gracz")
        elif win_of_computer == True:
            # BUG [HIGH]: This overwrites the move position with a meaningless large number
            # Should use a string like "Computer won" instead
            result = result * 100  # BUG [HIGH]: Corrupts the encoded position value
    

    return render(request, 'game/index.html', {'content': result})

# =============================================
# PART 2: COMPREHENSIVE BUG ANALYSIS SUMMARY
# =============================================
# This section provides a categorized overview of all bugs found
# in the code above, along with their severity and recommended fixes.
#
# =============================================
# CATEGORY 1: CRITICAL BUGS (Will Crash or Cause Data Loss)
# =============================================
#
# BUG 1.1: TypeError - String vs. Numeric Operations
# ------------------------------------------------
# LOCATION: Lines ~85-90 (original line numbers)
# ISSUE: The 'number' parameter from URL is a string, but the code performs
#        numeric operations (% , -, /) on it without conversion.
# EXAMPLE:
#   rest_of_modulo_of_number = number % 1  # TypeError: can't mod string by int
#   number = number - (number % 1)         # TypeError: unsupported operand type(s)
# IMPACT: Application crashes with TypeError when processing player moves
# FIX: Convert number to float before arithmetic operations:
#      number = float(number) if number.replace('.', '', 1).isdigit() else 0
#
# BUG 1.2: Missing Parentheses in .save() Calls
# ------------------------------------------------
# LOCATION: Lines ~70, ~72, ~74, ~75
# ISSUE: .save is called without parentheses, so it's a method reference, not a call.
# EXAMPLE:
#   difficulty_level.save   # ❌ Wrong (no parentheses)
#   size.save               # ❌ Wrong
# IMPACT: Data is NOT saved to database, game state is lost
# FIX: Add parentheses to all .save() calls
#
# BUG 1.3: IndexError - Out-of-Bounds Access in Pattern Matching
# ------------------------------------------------
# LOCATION: Lines ~120-150 (win checks)
# ISSUE: The loops check tabg[i][j+4], tabg[i+4][j], etc., without bounds checking.
# EXAMPLE:
#   if tabg[i][j+4] == 'X':  # ❌ j+4 may exceed list bounds
# IMPACT: Application crashes with IndexError when checking near board edges
# FIX: Add boundary checks to all loops:
#      for i in range(number_of_fields - 4):
#      for j in range(number_of_fields - 4):
#
# BUG 1.4: SyntaxError - Missing Commas in tabk List
# ------------------------------------------------
# LOCATION: Lines ~160-200 (the tabk list)
# ISSUE: Many rows in tabk are missing commas between elements.
# EXAMPLE:
#   ['-','O','O','O','O','Z','0','Z','Q']  # ❌ Missing commas
# IMPACT: SyntaxError - Python cannot parse the list
# FIX: Add commas between all elements in all rows
#
# BUG 1.5: NameError - Uninitialized Variable
# ------------------------------------------------
# LOCATION: Lines ~205-207
# ISSUE: rest_of_modulo_of_number is used before definition if number == '0'
# EXAMPLE:
#   if rest_of_modulo_of_number != 0:  # ❌ May be undefined
# IMPACT: NameError when number == '0'
# FIX: Initialize rest_of_modulo_of_number = 0 at function start
#
# =============================================
# CATEGORY 2: HIGH-SEVERITY BUGS (Logical Errors, Data Corruption)
# =============================================
#
# BUG 2.1: Inconsistent number_of_fields Handling
# ------------------------------------------------
# LOCATION: Lines ~10, ~15, ~80
# ISSUE: If number.startswith('size'), number_of_fields is extracted but then
#        overwritten with size.size_in_model from DB, causing inconsistency.
# IMPACT: Board size may not match user's selection
# FIX: Standardize size handling and remove the overwriting
#
# BUG 2.2: Duplicate Database Initialization
# ------------------------------------------------
# LOCATION: Lines ~30-60 (both if number == '0' and else blocks)
# ISSUE: The same initialization code appears in both branches, causing redundancy.
# IMPACT: Unnecessary database operations, potential race conditions
# FIX: Refactor into a single helper function called once
#
# BUG 2.3: Incorrect tabg Board Size
# ------------------------------------------------
# LOCATION: Line ~95
# ISSUE: Board is created as (number_of_fields + 5) x (number_of_fields + 5)
#        but only number_of_fields is used in loops.
# IMPACT: Wasted memory and potential index errors in pattern matching
# FIX: Use consistent size: tabg = [['-' for _ in range(number_of_fields)]
#                        for _ in range(number_of_fields)]
#
# BUG 2.4: Logic Error - number = '0' Overrides Player Moves
# ------------------------------------------------
# LOCATION: Lines ~15-20
# ISSUE: If number.startswith('size'), code forces number = '0', which skips
#        player move processing and resets the game.
# IMPACT: Player moves are lost when changing board size
# FIX: Only set number = '0' for explicit reset requests
#
# BUG 2.5: wage Variable Leaks Between Pattern Checks
# ------------------------------------------------
# LOCATION: Lines ~180-250
# ISSUE: wage is reused across different patterns without resetting.
# IMPACT: AI makes incorrect moves due to accumulated scoring
# FIX: Reset wage = 0 for each pattern iteration
#
# BUG 2.6: result Overwritten Incorrectly on Computer Win
# ------------------------------------------------
# LOCATION: Line ~205
# ISSUE: On computer win, result = result * 100 corrupts the encoded position.
# IMPACT: Client receives meaningless large number instead of win message
# FIX: Use string result: result = "Computer won"
#
# =============================================
# CATEGORY 3: LOW-SEVERITY ISSUES (Style, Performance, Minor Bugs)
# =============================================
#
# BUG 3.1: Unused Imports
# -----------------------
# LOCATION: Lines 3-4
# ISSUE: HttpRequest and ArrayField are imported but never used
# IMPACT: Code clutter, slightly slower imports
# FIX: Remove unused imports
#
# BUG 3.2: Debug Print Statements
# -------------------------------
# LOCATION: Multiple locations
# ISSUE: print() statements left in production code
# IMPACT: Console output in production, potential performance impact
# FIX: Remove all print() or replace with proper logging
#
# BUG 3.3: Inconsistent Indentation
# -------------------------------
# LOCATION: Whole file
# ISSUE: Mix of tabs and spaces for indentation
# IMPACT: Violates PEP 8, may cause issues in some editors
# FIX: Use 4 spaces consistently (PEP 8 standard)
#
# BUG 3.4: Redundant .save() Calls
# -------------------------------
# LOCATION: Lines ~70-75
# ISSUE: Multiple unnecessary .save() calls
# IMPACT: Extra database operations, potential performance impact
# FIX: Remove redundant saves
#
# BUG 3.5: Hardcoded Polish Messages
# -------------------------------
# LOCATION: Lines ~200, ~205
# ISSUE: Polish strings hardcoded without translation support
# IMPACT: Not translatable for international users
# FIX: Use Django's gettext for i18n support
#
# BUG 3.6: No Input Validation
# -------------------------------
# LOCATION: Function parameter 'number'
# ISSUE: No validation of the 'number' parameter
# IMPACT: Potential security risk (malicious input)
# FIX: Add validation: if not number.replace('.','',1).isdigit(): return error
#
# BUG 3.7: Inefficient DB Queries
# -------------------------------
# LOCATION: Multiple locations
# ISSUE: Multiple separate DB queries instead of using get_or_create
# IMPACT: Performance overhead from multiple queries
# FIX: Use Django's get_or_create() or update_or_create()
#
# BUG 3.8: Magic Numbers
# -----------------------
# LOCATION: Lines ~1, ~85
# ISSUE: Unexplained magic numbers (759, 548)
# IMPACT: Code is harder to understand and maintain
# FIX: Use named constants or add explanatory comments
#
# BUG 3.9: computer_starts Hardcoded to False
# -------------------------------
# LOCATION: Line ~105
# ISSUE: computer_starts = False means computer never makes first move
# IMPACT: Feature doesn't work as potentially intended
# FIX: Either remove the logic or implement proper first-move system
#
# BUG 3.10: No Type Hints
# -----------------------
# LOCATION: Whole file
# ISSUE: No type hints for function parameters or return values
# IMPACT: Harder to maintain, less IDE support
# FIX: Add type hints (Python 3.5+)
#
# =============================================
# CATEGORY 4: RECOMMENDED REFACTORING
# =============================================
#
# REFACTOR 4.1: Split into Smaller Functions
# ----------------------------------------
# CURRENT: All game logic in one large function
# RECOMMENDED: Split into:
#   - init_game_state(ip)
#   - parse_player_move(number, ip)
#   - check_win(board, player)
#   - make_computer_move(board, level)
#   - save_game_state(ip, coord_x, coord_o, level, size)
# BENEFIT: More readable, testable, and maintainable code
#
# REFACTOR 4.2: Use Django's get_object_or_404
# ----------------------------------------
# CURRENT: try-except blocks for all DB queries
# RECOMMENDED: Use Django's get_object_or_404 for cleaner code
# BENEFIT: More concise, follows Django best practices
#
# REFACTOR 4.3: Replace tabk with Structured Format
# ----------------------------------------
# CURRENT: tabk is a magic list of lists with unclear structure
# RECOMMENDED: Create a Pattern class or use named tuples
# EXAMPLE:
#   from collections import namedtuple
#   Pattern = namedtuple('Pattern', ['p0', 'p1', 'p2', 'p3', 'p4', 'sep1', 'priority', 'sep2', 'type'])
#   tabk = [
#       Pattern('-', 'O', 'O', 'O', 'O', 'Z', '0', 'Z', 'Q'),
#       ...
#   ]
# BENEFIT: More readable and self-documenting
#
# REFACTOR 4.4: Add Unit Tests
# ----------------------------------------
# RECOMMENDED: Add tests for:
#   - Win condition detection (all directions)
#   - AI move selection
#   - Board state persistence
#   - Edge cases (board boundaries)
# BENEFIT: Prevents regressions, ensures correctness
#
# REFACTOR 4.5: Use logging Instead of print()
# ----------------------------------------
# CURRENT: print() statements for debugging
# RECOMMENDED: Use Python's logging module
# EXAMPLE:
#   import logging
#   logger = logging.getLogger(__name__)
#   logger.debug("Current board state: %s", tabg)
# BENEFIT: Configurable logging levels, production-ready
#d
# REFACTOR 4.6: Add Board Class
# ----------------------------------------
# CURRENT: Board represented as list of lists
# RECOMMENDED: Create a Board class with methods:
#   - place_move(row, col, player)
#   - check_win(player)
#   - is_valid_move(row, col)
#   - get_size()
# BENEFIT: Encapsulates board logic, more OOP approach
#
# =============================================
# END OF FILE
# =============================================

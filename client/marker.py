import pygame
from pygame.draw import polygon

from constants import *
import utils
import math

class Marker(pygame.sprite.Sprite):
    def __init__(self, type: MarkType, square_start: str, square_end: str or None):
        super().__init__()
        self.type = type
        self.image = None

        if type == MarkType.CIRCLE:
            self.image = pygame.Surface((CIRCLE_SIZE * 2, CIRCLE_SIZE * 2), pygame.SRCALPHA)
            pygame.draw.circle(self.image, Colors.GRAY, (CIRCLE_SIZE, CIRCLE_SIZE), CIRCLE_SIZE)
            center_x, center_y = utils.get_center_of_square(square_start)
            self.rect = pygame.Rect(center_x - CIRCLE_SIZE, center_y - CIRCLE_SIZE, CIRCLE_SIZE * 2, CIRCLE_SIZE * 2)
            self.square = square_start

        elif type == MarkType.TARGET:
            self.image = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            pygame.draw.circle(
                self.image,
                Colors.GRAY,
                (SQUARE_SIZE // 2, SQUARE_SIZE // 2),
                SQUARE_SIZE // 2,
                width=10  # Hollow circle
            )
            center_x, center_y = utils.get_center_of_square(square_start)
            self.rect = pygame.Rect(center_x - SQUARE_SIZE // 2, center_y - SQUARE_SIZE // 2, SQUARE_SIZE, SQUARE_SIZE)
            self.square = square_start

        elif type == MarkType.YLW_SQUARE or type == MarkType.RED_SQUARE:
            x, y = utils.chess_coords_to_xy_coords(square_start)
            self.square = square_start
            self.image = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(self.image, Colors.YELLOW if type == MarkType.YLW_SQUARE else Colors.RED,
                             pygame.Rect(0, 0, SQUARE_SIZE, SQUARE_SIZE))
            self.rect = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
        elif type == MarkType.ARROW:
            row_start = int(square_start[1])
            row_end = int(square_end[1])
            col_start = ord(square_start[0]) - 97
            col_end = ord(square_end[0]) - 97

            if self.knight_move(square_start, square_end):
                # up || down
                if abs(col_start - col_end) < abs(row_start - row_end):
                    mid_square = square_start[0] + square_end[1]
                    bl, br, _, _, _ = self.__calc_arrow_pos_on_square(square_start, mid_square)
                    tr, tl, al, ar, at = self.__calc_arrow_pos_on_square(square_end, mid_square)

                    x_center_mid_square, y_center_mid_square = utils.get_center_of_square(mid_square)

                    x1_mid_square = x_center_mid_square - (((ARROW_THICKNESS / 2) * (col_start - col_end)) * (-1 if row_start < row_end or (row_start > row_end and col_start < col_end) else 1))
                    y1_mid_square = y_center_mid_square - (((ARROW_THICKNESS / 2) * (col_start - col_end)) * (-1 if row_start < row_end and col_start < col_end else 1))
                    x2_mid_square = x_center_mid_square + (((ARROW_THICKNESS / 2) * (col_start - col_end)) * (-1 if row_start < row_end or (row_start > row_end and col_start < col_end) else 1))
                    y2_mid_square = y_center_mid_square + (((ARROW_THICKNESS / 2) * (col_start - col_end)) * (-1 if row_start < row_end and col_start < col_end else 1))

                    tm = (x1_mid_square, y1_mid_square)
                    bm = (x2_mid_square, y2_mid_square)

                    if row_start < row_end and col_start < col_end: polygon_points = [bl, br, tm, tr, ar, at, al, tl, bm]
                    elif row_start > row_end and col_start > col_end: polygon_points = [bl, tm, tl, al, at, ar, tr, bm, br]
                    else: polygon_points = [br, bl, tm, tl, ar, at, al, tr, bm]

                else:
                    # left || right
                    mid_square = square_end[0] + square_start[1]
                    bl, br, _, _, _ = self.__calc_arrow_pos_on_square(square_start, mid_square)
                    tr, tl, al, ar, at = self.__calc_arrow_pos_on_square(square_end, mid_square)

                    x_center_mid_square, y_center_mid_square = utils.get_center_of_square(mid_square)

                    x1_mid_square = x_center_mid_square + (ARROW_THICKNESS / 2) * (row_start - row_end)
                    y1_mid_square = y_center_mid_square + (((ARROW_THICKNESS / 2) * (row_start - row_end)) * (-1 if (col_start > col_end and row_start < row_end) or (col_start < col_end and row_start > row_end) else 1))
                    x2_mid_square = x_center_mid_square - ((ARROW_THICKNESS / 2) * (row_start - row_end))
                    y2_mid_square = y_center_mid_square - (((ARROW_THICKNESS / 2) * (row_start - row_end)) * (-1 if (col_start > col_end and row_start < row_end) or (col_start < col_end and row_start > row_end) else 1))

                    tm = (x1_mid_square, y1_mid_square)
                    bm = (x2_mid_square, y2_mid_square)
                    polygon_points = [bl, br, tm, tr, ar, at, al, tl, bm]
            else:
                bl, br, _, _, _ = self.__calc_arrow_pos_on_square(square_start, square_end)
                tr, tl, al, ar, at = self.__calc_arrow_pos_on_square(square_end, square_start)
                polygon_points = [bl, br, tr, ar, at, al, tl]

            min_x = min(p[0] for p in polygon_points)
            min_y = min(p[1] for p in polygon_points)

            width = max(p[0] for p in polygon_points) - min_x
            height = max(p[1] for p in polygon_points) - min_y

            self.image = pygame.Surface((width, height), pygame.SRCALPHA)

            local_points = [(x - min_x, y - min_y) for (x, y) in polygon_points]

            pygame.draw.polygon(self.image, Colors.ORANGE, local_points)
            self.rect = pygame.Rect(min_x, min_y, width, height)
            self.square_start = square_start
            self.square_end = square_end
        else:
            raise Exception("Need to give type to marker")

    def __calc_arrow_pos_on_square(self, square_start: str, square_end: str):
        # https://excalidraw.com/#json=7-23APBjvjBT0hyPxF5Ao,2jGz6uwixaF8IjeJ-6J2oA
        x_start, y_start = utils.chess_coords_to_xy_coords(square_start)
        x_end, y_end = utils.chess_coords_to_xy_coords(square_end)

        x_square_center, y_square_center = utils.get_center_of_square(square_start)

        dx = x_end - x_start
        dy = y_end - y_start
        alpha = math.atan2(dy, dx)

        intersect_x = CIRCLE_IN_SQUARE_RADIUS * math.cos(alpha)
        intersect_y = CIRCLE_IN_SQUARE_RADIUS * math.sin(alpha)

        x_center = x_square_center + intersect_x
        y_center = y_square_center + intersect_y

        half_thickness = ARROW_THICKNESS / 2
        perpendicular_alpha = alpha + math.pi / 2

        x1 = x_center + half_thickness * math.cos(perpendicular_alpha)
        y1 = y_center + half_thickness * math.sin(perpendicular_alpha)
        x2 = x_center - half_thickness * math.cos(perpendicular_alpha)
        y2 = y_center - half_thickness * math.sin(perpendicular_alpha)

        x1_arrow_left = x_center + ((ARROW_POINT_WIDTH - ARROW_THICKNESS)/2) * math.cos(perpendicular_alpha)
        y1_arrow_left = y_center + ((ARROW_POINT_WIDTH - ARROW_THICKNESS)/2) * math.sin(perpendicular_alpha)
        x2_arrow_right = x_center - ((ARROW_POINT_WIDTH - ARROW_THICKNESS)/2) * math.cos(perpendicular_alpha)
        y2_arrow_right = y_center - ((ARROW_POINT_WIDTH - ARROW_THICKNESS)/2) * math.sin(perpendicular_alpha)
        x_tip, y_tip = utils.get_center_of_square(square_start)

        return (x1, y1), (x2, y2), (x1_arrow_left, y1_arrow_left), (x2_arrow_right, y2_arrow_right), (x_tip, y_tip)

    def knight_move(self, square_start: str, square_end: str):
        col1 = ord(square_start[0]) - ord('a')
        row1 = int(square_start[1]) - 1
        col2 = ord(square_end[0]) - ord('a')
        row2 = int(square_end[1]) - 1
        dcol = abs(col2 - col1)
        drow = abs(row2 - row1)
        return (dcol, drow) in [(1, 2), (2, 1)]
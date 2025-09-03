import csv

def get_csv_cell(file_path, row_index, column_index=0):
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        reader = list(csv.reader(csvfile))

        if row_index >= len(reader):
            raise IndexError(f"Row {row_index} does not exist in the file.")

        row = reader[row_index]

        if column_index >= len(row):
            raise IndexError(f"Column {column_index} does not exist in row {row_index}.")

        return str(row[column_index])


def count_occupied_rows(file_path):
    count = 0
    with open(file_path, mode='r', newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            # Count row only if it has at least one non-empty cell
            if any(cell.strip() for cell in row):
                count += 1
    return int(count)



import ezodf
import os

class ExcelManagerODS:
    def __init__(self, file_path):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f".ods file not found: {file_path}")
        self.file_path = file_path
        self.doc = ezodf.opendoc(file_path)
        self.sheet = self.doc.sheets[0]  # first sheet

        self.headers = {}
        header_row = self.sheet.row(0)
        for idx, cell in enumerate(header_row):
            if cell.value:
                self.headers[str(cell.value).strip().lower()] = idx

        required_cols = ['number', 'status']
        for col in required_cols:
            if col not in self.headers:
                raise ValueError(f"Spreadsheet must have '{col}' column")

        self.name_col = self.headers.get('name')
        self.number_col = self.headers['number']
        self.status_col = self.headers['status']

    def get_contacts(self):
        contacts = []
        for row_idx in range(1, self.sheet.nrows()):
            number_cell = self.sheet[row_idx, self.number_col]
            status_cell = self.sheet[row_idx, self.status_col]
            name_cell = self.sheet[row_idx, self.name_col] if self.name_col is not None else None

            number_raw = number_cell.value
            if number_raw is None:
                continue

            # Convert to string and strip leading/trailing whitespace ONLY (no digits/zeros stripped)
            number = str(number_raw).strip()

            status = status_cell.value.strip().lower() if status_cell.value else ''
            name = name_cell.value if name_cell else None

            if not number:
                continue

            contacts.append({
                'row': row_idx,
                'number': number,
                'status': status,
                'name': name
            })
        return contacts

    def update_status(self, row, status):
        self.sheet[row, self.status_col].set_value(str(status))
        self.save()

    def save(self):
        self.doc.save(self.file_path)  # type: ignore

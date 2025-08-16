from docx2pdf import convert as docx_to_pdf
import os
import comtypes.client

def convert(input_path, output_path):
    docx_to_pdf(input_path, output_path)

def convert_to_pdf(input_path: str, output_path: str):
    ext = os.path.splitext(input_path)[1].lower()

    word_exts = [".doc", ".docx"]
    excel_exts = [".xls", ".xlsx"]
    ppt_exts = [".ppt", ".pptx"]

    try:
        if ext in word_exts:
            word = comtypes.client.CreateObject("Word.Application")
            doc = word.Documents.Open(input_path)
            doc.SaveAs(output_path, FileFormat=17)
            doc.Close()
            word.Quit()

        elif ext in excel_exts:
            excel = comtypes.client.CreateObject("Excel.Application")
            wb = excel.Workbooks.Open(input_path)
            wb.ExportAsFixedFormat(0, output_path)
            wb.Close()
            excel.Quit()

        elif ext in ppt_exts:
            ppt = comtypes.client.CreateObject("PowerPoint.Application")
            ppt.Visible = 1
            presentation = ppt.Presentations.Open(input_path)
            presentation.SaveAs(output_path, 32)
            presentation.Close()
            ppt.Quit()
        else:
            raise ValueError("Unsupported file type for preview")

    except Exception as e:
        raise RuntimeError(f"Failed to convert to PDF: {str(e)}")
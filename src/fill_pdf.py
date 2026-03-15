from pdfrw import PdfReader, PdfWriter, PdfDict


def get_pdf_field_names(pdf_path: str) -> list:
    """Extract all fillable field names from a PDF.
    
    This is the CLI inspection tool mentioned in the proposal —
    lets you see what fields a PDF has before creating a mapping.
    """
    pdf = PdfReader(pdf_path)
    fields = []
    for page in pdf.pages:
        if page.Annots:
            for annot in page.Annots:
                if annot.T:
                    field_name = annot.T.strip("()")
                    fields.append(field_name)
    return fields


def fill_pdf(pdf_path: str, data: dict, field_mapping: dict, output_path: str):
    """Fill a PDF using name-based field matching.
    
    Unlike FireForm's positional filling (which breaks if field order
    changes), this matches by field name using a configurable mapping.
    
    Args:
        pdf_path: Path to the fillable PDF template
        data: Extracted incident data (JSON dict)
        field_mapping: Maps JSON keys to PDF field names
                       e.g. {"reporting_officer": "Officer Name"}
        output_path: Where to save the filled PDF
    """
    pdf = PdfReader(pdf_path)

    for page in pdf.pages:
        if not page.Annots:
            continue
        for annot in page.Annots:
            if not annot.T:
                continue
            field_name = annot.T.strip("()")

            # Find which JSON key maps to this PDF field
            for json_key, pdf_field in field_mapping.items():
                if pdf_field == field_name:
                    value = data.get(json_key)
                    if value is not None:
                        if isinstance(value, list):
                            value = ", ".join(value)
                        annot.update(PdfDict(V=str(value), AP=""))
                    break

    PdfWriter(output_path, trailer=pdf).write()
    print(f"Filled PDF saved to: {output_path}")
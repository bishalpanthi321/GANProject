import argparse
import os
import subprocess

try:
    from PyPDF2 import PdfMerger

    MERGE = True
except ImportError:
    print("Could not find PyPDF2. Leaving pdf files unmerged.")
    MERGE = False


# def main(files, pdf_name):
#     os_args = [
#         "jupyter",
#         "nbconvert",
#         "--log-level",
#         "CRITICAL",
#         "--to",
#         "pdf",
#     ]
#     for f in files:
#         os_args.append(f)
#         subprocess.run(os_args)
#         print("Created PDF {}.".format(f))
#     if MERGE:
#         pdfs = [f.split(".")[0] + ".pdf" for f in files]
#         merger = PdfMerger()
#         for pdf in pdfs:
#             merger.append(pdf)
#         merger.write(pdf_name)
#         merger.close()
#         for pdf in pdfs:
#             os.remove(pdf)

def main(files, pdf_name):
    created_pdfs = []
    
    for f in files:
        # Create command for each file individually
        os_args = [
            "jupyter",
            "nbconvert",
            "--log-level",
            "CRITICAL", 
            "--to",
            "pdf",
            f
        ]
        
        try:
            result = subprocess.run(os_args, capture_output=True, text=True, check=True)
            expected_pdf = f.replace('.ipynb', '.pdf')
            
            if os.path.exists(expected_pdf):
                print("Created PDF {}.".format(f))
                created_pdfs.append(expected_pdf)
            else:
                print("Warning: Expected PDF {} was not created.".format(expected_pdf))
                
        except subprocess.CalledProcessError as e:
            print("Error converting {}: {}".format(f, e.stderr))
        except Exception as e:
            print("Failed to convert {}: {}".format(f, str(e)))
    
    if MERGE and created_pdfs:
        try:
            merger = PdfMerger()
            for pdf in created_pdfs:
                if os.path.exists(pdf):
                    merger.append(pdf)
                    print("Added {} to merged PDF.".format(pdf))
            
            merger.write(pdf_name)
            merger.close()
            print("Created merged PDF: {}".format(pdf_name))
            
            # Clean up temporary PDF files
            for pdf in created_pdfs:
                if os.path.exists(pdf):
                    os.remove(pdf)
                    
        except Exception as e:
            print("Error merging PDFs: {}".format(str(e)))
            print("Individual PDF files have been kept.")
    else:
        print("Skipping PDF merge. Individual PDF files are available.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    # We pass in a explicit notebook arg so that we can provide an ordered list
    # and produce an ordered PDF.
    parser.add_argument("--notebooks", type=str, nargs="+", required=True)
    parser.add_argument("--pdf_filename", type=str, required=True)
    args = parser.parse_args()
    main(args.notebooks, args.pdf_filename)

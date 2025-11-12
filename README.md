            PDF Merger

- This endpoint for merging various file format into a single PDF file.
- Both the input and output files are send to postman request in base64 format.
- Otherthan PDF, All other files first convert to PDF before merging. Through this the file content and quality was never loose.

  Run Module for this PDF merger
  install Required libraries and run as uvicorn main:app --reload

  and in postman paste the url with endpoint
  In body-> raw -> JSON, in that Json Body paste the content like the below

  [
   {
    "filename": "invoice11.pdf",
    "mimetype": "application/pdf",
    "base64content": "..."
   },
   {
    "filename": "invoice12.png",
    "mimetype": "image/.png",
    "base64content": "..."
   }
  
]

Your output format looks like the below

   {
    "outputfilename": "merged_output.pdf",
    "outputmimetype": "application/pdf",
    "outputbase64content": "JVBERi0xLjUKJ..."
  }

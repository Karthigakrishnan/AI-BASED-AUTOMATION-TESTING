Set objExcel = CreateObject("Excel.Application")
objExcel.Visible = False
objExcel.DisplayAlerts = False

On Error Resume Next
Set objWb = objExcel.Workbooks.Open("C:\Users\HP\OneDrive\Documents\CAPSTONE\TestcasesF.xlsx")
If Err.Number <> 0 Then
    WScript.Echo "Error opening workbook."
    WScript.Quit 1
End If
On Error GoTo 0

Set objWs = objWb.Sheets("Test Steps")

Dim colTC, colStep, colAction, colElement, colData
For c = 1 To 15
    header = objWs.Cells(1, c).Value
    If Replace(LCase(header), " ", "") = "testcaseid" Then colTC = c
    If Replace(LCase(header), " ", "") = "step" Then colStep = c
    If Replace(LCase(header), " ", "") = "action" Then colAction = c
    If Replace(LCase(header), " ", "") = "element" Then colElement = c
    If Replace(LCase(header), " ", "") = "data" Then colData = c
Next

lastRow = objWs.UsedRange.Rows.Count
For r = lastRow To 2 Step -1
    tc = objWs.Cells(r, colTC).Value
    stepNum = objWs.Cells(r, colStep).Value
    If CStr(tc) = "TC003" Then
        If CStr(stepNum) = "8" Or CStr(stepNum) = "8.0" Then
            objWs.Cells(r, colAction).Value = "tap"
            objWs.Cells(r, colElement).Value = "A5"
            objWs.Cells(r, colData).Value = ""
            WScript.Echo "Modified Step 8"
        ElseIf CStr(stepNum) = "9" Or CStr(stepNum) = "9.0" Then
            objWs.Rows(r).Delete
            WScript.Echo "Deleted Step 9"
        End If
    End If
Next

objWb.Save
objWb.Close False
objExcel.Quit
WScript.Echo "Success"

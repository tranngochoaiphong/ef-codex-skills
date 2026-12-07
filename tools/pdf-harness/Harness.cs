// PDF generation harness: runs PdfFromDocxGenerator from the built Jolly.Eventleaf.dll without IIS or a sign-in.
// Build the web project first. Compile (C# 5 compiler that ships with .NET Framework):
//   C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /platform:x64 /r:Microsoft.CSharp.dll /r:System.Core.dll /out:<scratch>\Harness.exe Harness.cs
// Run with a timeout (Start-Process + WaitForExit(60000)); a bad page size hangs PdfSharp.
//   Harness.exe a.docx b.html ...          docx: ConvertDocxTemplateToHtml + GeneratePdfFromHtmlTemplate (Word page size)
//                                          html: GeneratePdfFromHtmlTemplate with Letter, plus the raw page count before trailing page removal
//   Harness.exe campaign|survey x.docx out.pdf   the public general survey / event survey certificate generator
// Output per page: operator counts (Tj = text, Do = image, re f = filled box) and the image "cm" matrix (drawn width, height, x, y).
// Render a PDF to PNG: powershell -File render.ps1 <pdf> <outPrefix>   (page size printed in DIPs, 96 per inch)
using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;

class Harness
{
   const string Bin = @"D:\Phong\Jolly Tech\jollytechnologies_working\Eventleaf\Jolly.Eventleaf\bin";

   static int Main(string[] args)
   {
      AppDomain.CurrentDomain.AssemblyResolve += (s, e) =>
      {
         var p = Path.Combine(Bin, new AssemblyName(e.Name).Name + ".dll");
         return File.Exists(p) ? Assembly.LoadFrom(p) : null;
      };
      var asm = Assembly.LoadFrom(Path.Combine(Bin, "Jolly.Eventleaf.dll"));
      var t = asm.GetType("Jolly.Eventleaf.Helpers.PdfGeneration.PdfFromDocxGenerator");
      var flags = BindingFlags.NonPublic | BindingFlags.Static;
      var convert = t.GetMethod("ConvertDocxTemplateToHtml", flags);
      var generate = t.GetMethod("GeneratePdfFromHtmlTemplate", flags);

      if (args[0] == "campaign" || args[0] == "survey")
      {
         var m = t.GetMethod(args[0] == "campaign" ? "GeneratePdfFromSurveyCampaignAttendanceCertificateDocxTemplate" : "GeneratePdfFromSurveyAttendanceCertificateDocxTemplate");
         var bytes = (byte[])m.Invoke(null, args[0] == "campaign"
            ? new object[] { new Uri(args[1]).AbsoluteUri, Path.GetFileName(args[1]), null }
            : new object[] { new Uri(args[1]).AbsoluteUri, Path.GetFileName(args[1]), null, "Survey", System.Globalization.CultureInfo.InvariantCulture, null });
         File.WriteAllBytes(args[2], bytes);
         Console.WriteLine(args[0] + " pdf bytes: " + (bytes == null ? "null" : bytes.Length.ToString()));
         return 0;
      }
      foreach (var file in args)
      {
         var callArgs = new object[] { new Uri(file).AbsoluteUri, Path.GetFileName(file), null };
         var html = file.EndsWith(".html") ? File.ReadAllText(file) : convert.Invoke(null, callArgs);
         foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches((string)html, "<img[^>]*>"))
            Console.WriteLine("   IMG: " + System.Text.RegularExpressions.Regex.Replace(m.Value, "base64,[^\"]*", "base64,..."));
         var sw = Stopwatch.StartNew();
         dynamic pdf = generate.Invoke(null, new object[] { html, callArgs[2] });
         sw.Stop();
         if (pdf == null) { Console.WriteLine(file + " -> pdf null"); continue; }
         Assembly pdfAsm = ((object)pdf).GetType().Assembly;
         if (file.EndsWith(".html"))
         {
            var gen = AppDomain.CurrentDomain.GetAssemblies().SelectMany(a => { try { return a.GetTypes(); } catch { return new Type[0]; } })
               .First(x => x.Name == "PdfGenerator" && x.GetMethods().Any(m => m.Name == "GeneratePdf" && m.GetParameters().Length > 1 && m.GetParameters()[1].ParameterType.Name == "PdfGenerateConfig"));
            var m2 = gen.GetMethods().First(m => m.Name == "GeneratePdf" && m.GetParameters()[1].ParameterType.Name == "PdfGenerateConfig");
            dynamic cfg = Activator.CreateInstance(m2.GetParameters()[1].ParameterType);
            cfg.PageSize = (dynamic)Enum.Parse(cfg.PageSize.GetType(), "Letter");
            cfg.MarginTop = 40; cfg.MarginBottom = 40; cfg.MarginLeft = 30; cfg.MarginRight = 30;
            var ps = m2.GetParameters().Select((p, i) => i == 0 ? html : i == 1 ? (object)cfg : (p.HasDefaultValue ? p.DefaultValue : null)).ToArray();
            dynamic raw = m2.Invoke(null, ps);
            object rawLast = raw.Pages[raw.PageCount - 1];
            var rawItems = new System.Collections.Generic.List<object>();
            foreach (object o in (IEnumerable)pdfAsm.GetType("PdfSharp.Pdf.Content.ContentReader").GetMethod("ReadContent", new[] { rawLast.GetType() }).Invoke(null, new[] { rawLast })) rawItems.Add(o);
            var rawOpType = pdfAsm.GetType("PdfSharp.Pdf.Content.Objects.COperator");
            Console.WriteLine("   raw pages before removal: " + raw.PageCount + ", raw last page ops: " + string.Join(" ", rawItems.Where(o => rawOpType.IsInstanceOfType(o)).Select(o => (string)rawOpType.GetProperty("Name").GetValue(o))));
         }
         var reader = pdfAsm.GetType("PdfSharp.Pdf.Content.ContentReader");
         var opType = pdfAsm.GetType("PdfSharp.Pdf.Content.Objects.COperator");
         Console.WriteLine("{0} -> wordPageSize={1} pages={2} size={3}x{4} ({5} ms)", Path.GetFileName(file), callArgs[2] ?? "null (Letter)",
            pdf.PageCount, pdf.Pages[0].Width.Point, pdf.Pages[0].Height.Point, sw.ElapsedMilliseconds);
         for (int i = 0; i < pdf.PageCount; i++)
         {
            object page = pdf.Pages[i];
            var seq = (IEnumerable)reader.GetMethod("ReadContent", new[] { page.GetType() }).Invoke(null, new[] { page });
            var items = new System.Collections.Generic.List<object>();
            foreach (object o in seq) items.Add(o);
            var ops = items.Where(o => opType.IsInstanceOfType(o))
               .GroupBy(o => (string)opType.GetProperty("Name").GetValue(o))
               .Select(g => g.Key + "=" + g.Count());
            Console.WriteLine("   page {0}: {1}", i + 1, string.Join(" ", ops));
            foreach (var o in items.Where(o => opType.IsInstanceOfType(o) && (string)opType.GetProperty("Name").GetValue(o) == "cm"))
            {
               var operands = new System.Collections.Generic.List<string>();
               foreach (object x in (IEnumerable)opType.GetProperty("Operands").GetValue(o)) operands.Add(x.ToString());
               Console.WriteLine("      cm " + string.Join(" ", operands));
            }
         }
      }
      return 0;
   }
}

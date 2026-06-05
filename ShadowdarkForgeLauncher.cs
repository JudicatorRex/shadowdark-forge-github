using System;
using System.Diagnostics;
using System.IO;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;

internal static class ShadowdarkForgeLauncher
{
    private const string LocalUrl = "http://localhost:8501";

    [STAThread]
    private static void Main()
    {
        string appDir = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(appDir, ".venv", "Scripts", "python.exe");
        string app = Path.Combine(appDir, "app.py");

        if (!File.Exists(python))
        {
            MessageBox.Show(
                "Could not find .venv\\Scripts\\python.exe. Rebuild the Python environment first.",
                "Shadowdark Forge",
                MessageBoxButtons.OK,
                MessageBoxIcon.Error);
            return;
        }

        if (!File.Exists(app))
        {
            MessageBox.Show(
                "Could not find app.py beside this launcher.",
                "Shadowdark Forge",
                MessageBoxButtons.OK,
                MessageBoxIcon.Error);
            return;
        }

        if (!IsServerRunning())
        {
            StartStreamlit(appDir, python);
            Thread.Sleep(2500);
        }

        OpenBrowser();
    }

    private static bool IsServerRunning()
    {
        TcpClient client = null;
        try
        {
            client = new TcpClient();
            IAsyncResult result = client.BeginConnect("127.0.0.1", 8501, null, null);
            bool connected = result.AsyncWaitHandle.WaitOne(350);
            if (!connected)
            {
                return false;
            }

            client.EndConnect(result);
            return true;
        }
        catch
        {
            return false;
        }
        finally
        {
            if (client != null)
            {
                client.Close();
            }
        }
    }

    private static void StartStreamlit(string appDir, string python)
    {
        ProcessStartInfo startInfo = new ProcessStartInfo
        {
            FileName = python,
            Arguments = "-m streamlit run app.py --server.port 8501 --server.headless true",
            WorkingDirectory = appDir,
            UseShellExecute = false,
            CreateNoWindow = true
        };

        Process.Start(startInfo);
    }

    private static void OpenBrowser()
    {
        string edge = FindEdge();
        if (!string.IsNullOrEmpty(edge))
        {
            try
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = edge,
                    Arguments = "--new-window --app=\"" + LocalUrl + "\"",
                    UseShellExecute = false
                });
                return;
            }
            catch
            {
                // Fall back to the default browser below.
            }
        }

        Process.Start(new ProcessStartInfo
        {
            FileName = LocalUrl,
            UseShellExecute = true
        });
    }

    private static string FindEdge()
    {
        string[] candidates =
        {
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Microsoft", "Edge", "Application", "msedge.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "Microsoft", "Edge", "Application", "msedge.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Microsoft", "Edge", "Application", "msedge.exe")
        };

        foreach (string candidate in candidates)
        {
            if (File.Exists(candidate))
            {
                return candidate;
            }
        }

        return null;
    }
}

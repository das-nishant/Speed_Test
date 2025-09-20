import tkinter as tk
from tkinter import ttk, messagebox
import speedtest
import threading
from PIL import Image, ImageTk  

class SpeedTestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Internet Speed Test")
        self.root.geometry("450x420")  
        self.root.resizable(False, False)
        self.root.configure(bg="#F0F0F0") 

        # Load icons - NO MORE POPUP IF NOT FOUND
        # If icons are not found, self.play_icon_img/self.reset_icon_img will remain None,
        # and the buttons will just show text.
        self.play_icon_img = None
        self.reset_icon_img = None
        try:
            self.play_icon_img = ImageTk.PhotoImage(Image.open("play_icon.png").resize((24, 24)))
            self.reset_icon_img = ImageTk.PhotoImage(Image.open("refresh_icon.png").resize((24, 24)))
        except FileNotFoundError:
            # Icons not found, they will remain None.
            # No warning message will be shown.
            pass
        except Exception as e:
            # Catch other potential errors during image loading but still don't show a popup
            # print(f"Error loading icons: {e}") # You could uncomment this for debugging
            pass


        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam') 

        
        self.style.configure('TFrame', background='#F0F0F0')
        self.style.configure('TLabel', background='#F0F0F0', font=('Segoe UI', 11))
        self.style.configure('Header.TLabel', background='#F0F0F0', font=('Segoe UI', 16, 'bold'), foreground='#333333')
        self.style.configure('Result.TLabel', background='#F0F0F0', font=('Segoe UI', 12, 'bold'), foreground='#0056b3') # Blue for results
        self.style.configure('Status.TLabel', background='#F0F0F0', font=('Segoe UI', 10, 'italic'), foreground='#555555')
 
        self.style.map('Start.TButton',
                       background=[('active', '#007bff'), ('!disabled', '#007bff')],
                       foreground=[('active', 'white'), ('!disabled', 'white')])
        self.style.configure('Start.TButton', font=('Segoe UI', 12, 'bold'), padding=10, borderwidth=0, relief='flat')

        self.style.map('Reset.TButton',
                       background=[('active', '#6c757d'), ('!disabled', '#6c757d')],
                       foreground=[('active', 'white'), ('!disabled', 'white')])
        self.style.configure('Reset.TButton', font=('Segoe UI', 10), padding=8, borderwidth=0, relief='flat')

    
        self.style.configure("green.Horizontal.TProgressbar", foreground='green', background='green')


    def create_widgets(self):
        
        main_frame = ttk.Frame(self.root, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        
        header_label = ttk.Label(main_frame, text="Internet Speed Tester", style='Header.TLabel')
        header_label.pack(pady=(0, 15))
 
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(pady=5, fill=tk.X)

        self.status_label = ttk.Label(status_frame, text="Click 'Start Test' to begin.", style='Status.TLabel')
        self.status_label.pack(side=tk.TOP, anchor=tk.W)

        self.progressbar = ttk.Progressbar(status_frame, orient="horizontal", length=350, mode="determinate", style="green.Horizontal.TProgressbar")
        self.progressbar.pack(pady=(5, 15), fill=tk.X)

        
        results_frame = ttk.Frame(main_frame)
        results_frame.pack(pady=10, fill=tk.X)

        self.ping_label = ttk.Label(results_frame, text="Ping: N/A", style='Result.TLabel')
        self.ping_label.pack(anchor=tk.W, pady=2)

        self.download_label = ttk.Label(results_frame, text="Download: N/A", style='Result.TLabel')
        self.download_label.pack(anchor=tk.W, pady=2)

        self.upload_label = ttk.Label(results_frame, text="Upload: N/A", style='Result.TLabel')
        self.upload_label.pack(anchor=tk.W, pady=2)

        
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(pady=20)

        
        self.start_button = ttk.Button(buttons_frame, text="Start Test", command=self.start_speed_test_thread,
                                       style='Start.TButton', image=self.play_icon_img, compound=tk.LEFT)
        self.start_button.pack(side=tk.LEFT, padx=10)

        self.reset_button = ttk.Button(buttons_frame, text="Reset", command=self.reset_labels,
                                       style='Reset.TButton', image=self.reset_icon_img, compound=tk.LEFT)
        self.reset_button.pack(side=tk.LEFT, padx=10)
 

    def update_status_and_progress(self, message, progress_value=None):
        self.status_label.config(text=message)
        if progress_value is not None:
            self.progressbar['value'] = progress_value
        self.root.update_idletasks() 

    def run_speed_test(self):
        self.start_button.config(state=tk.DISABLED)
        self.reset_button.config(state=tk.DISABLED) 
        self.reset_labels(initial_state=False) 
        self.progressbar['value'] = 0

        try:
            self.update_status_and_progress("Finding best server...", 10)
            st = speedtest.Speedtest()
            st.get_best_server()
            server_name = st.results.server['sponsor']
            self.update_status_and_progress(f"Connected to {server_name} ({st.results.server['country']}). Running download test...", 25)

            def download_callback(block_read, current, total):
                progress = 25 + (current / total) * 35  
                self.update_status_and_progress(f"Downloading... {current / (1024*1024):.2f}/{total / (1024*1024):.2f} MB", progress)

            def upload_callback(block_read, current, total):
                progress = 60 + (current / total) * 35 
                self.update_status_and_progress(f"Uploading... {current / (1024*1024):.2f}/{total / (1024*1024):.2f} MB", progress)

            st.download(callback=download_callback)
            download_speed = st.results.download / 1_000_000

            self.update_status_and_progress("Running upload test...", 60)
            st.upload(callback=upload_callback)
            upload_speed = st.results.upload / 1_000_000

            ping = st.results.ping

            self.update_status_and_progress("Test Complete!", 100)
            self.ping_label.config(text=f"Ping: {ping:.2f} ms")
            self.download_label.config(text=f"Download: {download_speed:.2f} Mbps")
            self.upload_label.config(text=f"Upload: {upload_speed:.2f} Mbps")

        except speedtest.SpeedtestException as e:
            messagebox.showerror("Speed Test Error", f"An error occurred: {e}\nPlease check your internet connection.")
            self.update_status_and_progress("Test Failed!", 0)
            self.reset_labels(initial_state=True)
        except Exception as e:
            messagebox.showerror("General Error", f"An unexpected error occurred: {e}")
            self.update_status_and_progress("Test Failed!", 0)
            self.reset_labels(initial_state=True)
        finally:
            self.start_button.config(state=tk.NORMAL)
            self.reset_button.config(state=tk.NORMAL)

    def start_speed_test_thread(self):
        test_thread = threading.Thread(target=self.run_speed_test)
        test_thread.daemon = True
        test_thread.start()

    def reset_labels(self, initial_state=True):
        self.ping_label.config(text="Ping: N/A")
        self.download_label.config(text="Download: N/A")
        self.upload_label.config(text="Upload: N/A")
        self.progressbar['value'] = 0
        if initial_state:
            self.status_label.config(text="Click 'Start Test' to begin.")


if __name__ == "__main__":
    root = tk.Tk()
    app = SpeedTestApp(root)
    root.mainloop()
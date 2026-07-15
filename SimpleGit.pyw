from logging import root
import os
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext


class GitController:
    """Camada simples para executar comandos Git via subprocess."""

    def __init__(self, repo_path=None):
        self.repo_path = repo_path

    def set_repo(self, repo_path):
        self.repo_path = repo_path

    def run(self, args, description="Comando Git", check=False):
        if not self.repo_path:
            return 1, "Nenhum projeto selecionado."

        try:
            completed = subprocess.run(
                args,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=check,
            )
            output = (completed.stdout or "").strip()
            error = (completed.stderr or "").strip()
            result = "\n".join(part for part in [output, error] if part)
            return completed.returncode, result or f"{description} concluído."
        except FileNotFoundError:
            return 1, "Git não foi encontrado no sistema."
        except subprocess.CalledProcessError as exc:
            error = (exc.stderr or "").strip() or str(exc)
            return exc.returncode, error

    def is_git_repo(self):
        code, _ = self.run(["git", "rev-parse", "--is-inside-work-tree"])
        return code == 0

    def init_repo(self):
        return self.run(["git", "init"], description="Inicialização do repositório")

    def get_current_branch(self):
        code, output = self.run(["git", "branch", "--show-current"])
        if code == 0:
            return output or "(sem branch atual)"
        return "Erro"

    def get_last_commit(self):
        code, output = self.run(["git", "log", "-1", "--pretty=format:%H%n%an%n%ad%n%s", "--date=short"])
        if code == 0:
            return output or "Nenhum commit ainda."
        return output or "Erro ao consultar último commit."

    def get_status(self):
        code, output = self.run(["git", "status", "--short", "--branch"])
        if code == 0:
            return output or "Nenhuma alteração pendente."
        return output or "Erro ao consultar status."

    def get_remote(self):
        code, output = self.run(["git", "remote", "get-url", "origin"])
        if code == 0:
            return output or "Nenhum remote configurado."
        return "Nenhum remote configurado."

    def get_modified_files(self):
        code, output = self.run(["git", "status", "--porcelain"])
        if code == 0:
            return [line[3:] for line in output.splitlines() if line.strip()]
        return []

    def stage_all(self):
        return self.run(["git", "add", "."], description="Stage de todos os arquivos")

    def commit(self, message):
        return self.run(["git", "commit", "-m", message], description="Commit")

    def commit_and_push(self, message):
        code, output = self.commit(message)
        if code != 0:
            return code, output
        return self.push()

    def push(self):
        return self.run(["git", "push"], description="Push")

    def pull(self):
        return self.run(["git", "pull"], description="Pull")

    def fetch(self):
        return self.run(["git", "fetch", "--all"], description="Fetch")

    def list_branches(self):
        code, output = self.run(["git", "branch", "--format=%(refname:short)"])
        if code == 0:
            return [line.strip() for line in output.splitlines() if line.strip()]
        return []

    def create_branch(self, name):
        return self.run(["git", "branch", name], description="Criação de branch")

    def switch_branch(self, name):
        return self.run(["git", "checkout", name], description="Troca de branch")

    def delete_branch(self, name, force=False):
        args = ["git", "branch", "-D" if force else "-d", name]
        return self.run(args, description="Exclusão de branch")

    def rename_branch(self, old_name, new_name):
        return self.run(["git", "branch", "-m", old_name, new_name], description="Renomear branch")

    def merge_branch(self, source, target):
        code, _ = self.switch_branch(target)
        if code != 0:
            return code, _
        return self.run(["git", "merge", source], description="Merge")

    def list_history(self):
        code, output = self.run(["git", "log", "--oneline", "--decorate", "-20"])
        if code == 0:
            return output.splitlines()
        return []

    def checkout_ref(self, ref):
        return self.run(["git", "checkout", ref], description="Checkout")

    def revert_commit(self, ref):
        return self.run(["git", "revert", "--no-edit", ref], description="Revert")

    def cherry_pick(self, ref):
        return self.run(["git", "cherry-pick", ref], description="Cherry-pick")

    def set_user_name(self, name):
        return self.run(["git", "config", "user.name", name], description="Configurar nome")

    def set_user_email(self, email):
        return self.run(["git", "config", "user.email", email], description="Configurar e-mail")

    def set_remote_origin(self, url):
        return self.run(["git", "remote", "set-url", "origin", url], description="Configurar remote")


class GitDesktopApp:
    """Aplicação principal do Git Desktop simples."""

    def __init__(self, root):
        self.root = root
        self.controller = GitController()
        self.build_ui()
        self.select_project_folder()

    def build_ui(self):
        self.root.title("SimpleGit - Git Desktop Simples")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)

        self.top_frame = ttk.Frame(self.root, padding=10)
        self.top_frame.pack(fill="x")

        ttk.Label(self.top_frame, text="Projeto:").pack(side="left")
        self.project_var = tk.StringVar()
        self.project_entry = ttk.Entry(self.top_frame, textvariable=self.project_var, width=70)
        self.project_entry.pack(side="left", padx=5)
        ttk.Button(self.top_frame, text="Selecionar pasta", command=self.select_project_folder).pack(side="left", padx=5)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.dashboard_tab = ttk.Frame(self.notebook)
        self.commit_tab = ttk.Frame(self.notebook)
        self.branch_tab = ttk.Frame(self.notebook)
        self.merge_tab = ttk.Frame(self.notebook)
        self.remote_tab = ttk.Frame(self.notebook)
        self.history_tab = ttk.Frame(self.notebook)
        self.config_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.commit_tab, text="Commit")
        self.notebook.add(self.branch_tab, text="Branch")
        self.notebook.add(self.merge_tab, text="Merge")
        self.notebook.add(self.remote_tab, text="Push/Pull")
        self.notebook.add(self.history_tab, text="Histórico")
        self.notebook.add(self.config_tab, text="Configurações")

        self.create_dashboard_tab()
        self.create_commit_tab()
        self.create_branch_tab()
        self.create_merge_tab()
        self.create_remote_tab()
        self.create_history_tab()
        self.create_config_tab()

        self.output_frame = ttk.LabelFrame(self.root, text="Saída")
        self.output_frame.pack(fill="both", padx=10, pady=(0, 10))
        self.output_text = scrolledtext.ScrolledText(self.output_frame, height=10, wrap="word")
        self.output_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.output_text.configure(state="disabled")

        self.status_var = tk.StringVar(value="Pronto")
        self.status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_bar.pack(fill="x", padx=10, pady=(0, 10))

        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack_forget()

    def create_dashboard_tab(self):
        frame = self.dashboard_tab
        ttk.Label(frame, text="Branch atual:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.branch_label = ttk.Label(frame, text="")
        self.branch_label.grid(row=0, column=1, sticky="w", padx=10, pady=8)

        ttk.Label(frame, text="Último commit:").grid(row=1, column=0, sticky="nw", padx=10, pady=8)
        self.last_commit_text = tk.Text(frame, height=6, width=80, wrap="word")
        self.last_commit_text.grid(row=1, column=1, padx=10, pady=8, sticky="nsew")
        self.last_commit_text.configure(state="disabled")

        ttk.Label(frame, text="Status:").grid(row=2, column=0, sticky="nw", padx=10, pady=8)
        self.status_text = tk.Text(frame, height=6, width=80, wrap="word")
        self.status_text.grid(row=2, column=1, padx=10, pady=8, sticky="nsew")
        self.status_text.configure(state="disabled")

        ttk.Label(frame, text="Remote:").grid(row=3, column=0, sticky="w", padx=10, pady=8)
        self.remote_label = ttk.Label(frame, text="")
        self.remote_label.grid(row=3, column=1, sticky="w", padx=10, pady=8)

        ttk.Button(frame, text="Atualizar dashboard", command=self.refresh_dashboard).grid(row=4, column=1, sticky="w", padx=10, pady=8)

        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)
        frame.rowconfigure(2, weight=1)

    def create_commit_tab(self):
        frame = self.commit_tab
        ttk.Label(frame, text="Arquivos modificados:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.modified_files = tk.Listbox(frame, height=10, width=90)
        self.modified_files.grid(row=1, column=0, columnspan=3, padx=10, pady=5, sticky="nsew")

        ttk.Button(frame, text="Stage All", command=self.stage_all).grid(row=2, column=0, padx=10, pady=8, sticky="w")
        ttk.Button(frame, text="Atualizar lista", command=self.refresh_commit_tab).grid(row=2, column=1, padx=10, pady=8, sticky="w")

        ttk.Label(frame, text="Mensagem do commit:").grid(row=3, column=0, sticky="w", padx=10, pady=8)
        self.commit_message = ttk.Entry(frame, width=80)
        self.commit_message.grid(row=3, column=1, padx=10, pady=8, sticky="ew")

        ttk.Button(frame, text="Commit", command=self.commit_action).grid(row=4, column=0, padx=10, pady=8, sticky="w")
        ttk.Button(frame, text="Commit + Push", command=self.commit_and_push_action).grid(row=4, column=1, padx=10, pady=8, sticky="w")

        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(1, weight=1)

    def create_branch_tab(self):
        frame = self.branch_tab
        ttk.Label(frame, text="Branches:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.branch_listbox = tk.Listbox(frame, height=12, width=50)
        self.branch_listbox.grid(row=1, column=0, rowspan=5, padx=10, pady=5, sticky="nsew")

        ttk.Label(frame, text="Nova branch:").grid(row=1, column=1, sticky="w", padx=10, pady=5)
        self.new_branch_entry = ttk.Entry(frame, width=30)
        self.new_branch_entry.grid(row=1, column=2, padx=10, pady=5, sticky="ew")
        ttk.Button(frame, text="Criar", command=self.create_branch_action).grid(row=1, column=3, padx=10, pady=5, sticky="w")

        ttk.Label(frame, text="Trocar para:").grid(row=2, column=1, sticky="w", padx=10, pady=5)
        self.switch_branch_entry = ttk.Entry(frame, width=30)
        self.switch_branch_entry.grid(row=2, column=2, padx=10, pady=5, sticky="ew")
        ttk.Button(frame, text="Trocar", command=self.switch_branch_action).grid(row=2, column=3, padx=10, pady=5, sticky="w")

        ttk.Label(frame, text="Renomear:").grid(row=3, column=1, sticky="w", padx=10, pady=5)
        self.rename_old_entry = ttk.Entry(frame, width=20)
        self.rename_old_entry.grid(row=3, column=2, padx=5, pady=5, sticky="ew")
        self.rename_new_entry = ttk.Entry(frame, width=20)
        self.rename_new_entry.grid(row=3, column=3, padx=5, pady=5, sticky="ew")
        ttk.Button(frame, text="Renomear", command=self.rename_branch_action).grid(row=3, column=4, padx=10, pady=5, sticky="w")

        ttk.Button(frame, text="Excluir branch selecionada", command=self.delete_branch_action).grid(row=4, column=1, columnspan=2, padx=10, pady=8, sticky="w")
        ttk.Button(frame, text="Atualizar lista", command=self.refresh_branch_tab).grid(row=5, column=1, columnspan=2, padx=10, pady=8, sticky="w")

        frame.columnconfigure(2, weight=1)
        frame.rowconfigure(1, weight=1)

    def create_merge_tab(self):
        frame = self.merge_tab
        ttk.Label(frame, text="Branch origem:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.merge_source = ttk.Combobox(frame, state="readonly", width=40)
        self.merge_source.grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        ttk.Label(frame, text="Branch destino:").grid(row=1, column=0, sticky="w", padx=10, pady=8)
        self.merge_target = ttk.Combobox(frame, state="readonly", width=40)
        self.merge_target.grid(row=1, column=1, padx=10, pady=8, sticky="ew")

        ttk.Button(frame, text="Executar merge", command=self.merge_action).grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="w")
        ttk.Button(frame, text="Atualizar branches", command=self.refresh_merge_tab).grid(row=3, column=0, columnspan=2, padx=10, pady=5, sticky="w")

        frame.columnconfigure(1, weight=1)

    def create_remote_tab(self):
        frame = self.remote_tab
        ttk.Button(frame, text="Push", command=self.push_action).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ttk.Button(frame, text="Pull", command=self.pull_action).grid(row=0, column=1, padx=10, pady=10, sticky="w")
        ttk.Button(frame, text="Fetch", command=self.fetch_action).grid(row=0, column=2, padx=10, pady=10, sticky="w")

    def create_history_tab(self):
        frame = self.history_tab
        self.history_text = tk.Text(frame, height=15, width=120, wrap="word")
        self.history_text.grid(row=0, column=0, columnspan=4, padx=10, pady=8, sticky="nsew")
        self.history_text.configure(state="disabled")

        ttk.Label(frame, text="Ref/commit:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        self.history_ref = ttk.Entry(frame, width=40)
        self.history_ref.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        ttk.Button(frame, text="Checkout", command=self.checkout_action).grid(row=1, column=2, padx=10, pady=5, sticky="w")
        ttk.Button(frame, text="Revert", command=self.revert_action).grid(row=1, column=3, padx=10, pady=5, sticky="w")
        ttk.Button(frame, text="Cherry-pick", command=self.cherry_pick_action).grid(row=1, column=4, padx=10, pady=5, sticky="w")
        ttk.Button(frame, text="Atualizar histórico", command=self.refresh_history_tab).grid(row=2, column=0, columnspan=2, padx=10, pady=8, sticky="w")

        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(0, weight=1)

    def create_config_tab(self):
        frame = self.config_tab
        ttk.Label(frame, text="Nome Git:").grid(row=0, column=0, sticky="w", padx=10, pady=8)
        self.git_name_entry = ttk.Entry(frame, width=40)
        self.git_name_entry.grid(row=0, column=1, padx=10, pady=8, sticky="ew")
        ttk.Button(frame, text="Salvar nome", command=self.set_name_action).grid(row=0, column=2, padx=10, pady=8, sticky="w")

        ttk.Label(frame, text="E-mail Git:").grid(row=1, column=0, sticky="w", padx=10, pady=8)
        self.git_email_entry = ttk.Entry(frame, width=40)
        self.git_email_entry.grid(row=1, column=1, padx=10, pady=8, sticky="ew")
        ttk.Button(frame, text="Salvar e-mail", command=self.set_email_action).grid(row=1, column=2, padx=10, pady=8, sticky="w")

        ttk.Label(frame, text="Remote origin:").grid(row=2, column=0, sticky="w", padx=10, pady=8)
        self.remote_origin_entry = ttk.Entry(frame, width=40)
        self.remote_origin_entry.grid(row=2, column=1, padx=10, pady=8, sticky="ew")
        ttk.Button(frame, text="Salvar remote", command=self.set_remote_action).grid(row=2, column=2, padx=10, pady=8, sticky="w")

        frame.columnconfigure(1, weight=1)

    def select_project_folder(self):
        folder = filedialog.askdirectory(title="Selecione uma pasta de projeto")
        if not folder:
            folder = os.getcwd()
        self.project_var.set(folder)
        self.controller.set_repo(folder)
        if not self.controller.is_git_repo():
            answer = messagebox.askyesno("Repositório não encontrado", "Deseja criar um repositório Git nesta pasta?")
            if answer:
                code, output = self.controller.init_repo()
                self.show_output(output, success=code == 0)
                if code != 0:
                    self.set_status("Falha ao inicializar repositório")
                    return
            else:
                self.show_output("Nenhum repositório Git encontrado nesta pasta.", success=False)
        self.refresh_all_tabs()
        self.set_status(f"Projeto aberto: {folder}")

    def refresh_all_tabs(self):
        self.refresh_dashboard()
        self.refresh_commit_tab()
        self.refresh_branch_tab()
        self.refresh_merge_tab()
        self.refresh_history_tab()

    def refresh_dashboard(self):
        if not self.controller.repo_path:
            return
        branch = self.controller.get_current_branch()
        last_commit = self.controller.get_last_commit()
        status = self.controller.get_status()
        remote = self.controller.get_remote()
        self.branch_label.config(text=branch)
        self.set_text(self.last_commit_text, last_commit)
        self.set_text(self.status_text, status)
        self.remote_label.config(text=remote)
        self.set_status("Dashboard atualizado")

    def refresh_commit_tab(self):
        files = self.controller.get_modified_files()
        self.modified_files.delete(0, tk.END)
        if files:
            for item in files:
                self.modified_files.insert(tk.END, item)
        else:
            self.modified_files.insert(tk.END, "Nenhuma alteração pendente")

    def refresh_branch_tab(self):
        branches = self.controller.list_branches()
        self.branch_listbox.delete(0, tk.END)
        for branch in branches:
            self.branch_listbox.insert(tk.END, branch)

    def refresh_merge_tab(self):
        branches = self.controller.list_branches()
        self.merge_source['values'] = branches
        self.merge_target['values'] = branches

    def refresh_history_tab(self):
        history = self.controller.list_history()
        self.set_text(self.history_text, "\n".join(history) if history else "Nenhum histórico disponível")

    def stage_all(self):
        self.run_with_progress(self.controller.stage_all, "Stage All")
        self.refresh_commit_tab()

    def commit_action(self):
        message = self.commit_message.get().strip()
        if not message:
            messagebox.showwarning("Mensagem necessária", "Informe uma mensagem para o commit.")
            return
        self.run_with_progress(lambda: self.controller.commit(message), "Commit")
        self.commit_message.delete(0, tk.END)
        self.refresh_all_tabs()

    def commit_and_push_action(self):
        message = self.commit_message.get().strip()
        if not message:
            messagebox.showwarning("Mensagem necessária", "Informe uma mensagem para o commit.")
            return
        if not messagebox.askyesno("Confirmar", "Deseja criar o commit e enviar para o remoto?"):
            return
        self.run_with_progress(lambda: self.controller.commit_and_push(message), "Commit + Push")
        self.commit_message.delete(0, tk.END)
        self.refresh_all_tabs()

    def create_branch_action(self):
        name = self.new_branch_entry.get().strip()
        if not name:
            return
        if not messagebox.askyesno("Confirmar", f"Criar a branch '{name}'?"):
            return
        self.run_with_progress(lambda: self.controller.create_branch(name), "Criação de branch")
        self.new_branch_entry.delete(0, tk.END)
        self.refresh_branch_tab()
        self.refresh_merge_tab()

    def switch_branch_action(self):
        name = self.switch_branch_entry.get().strip()
        if not name:
            return
        if not messagebox.askyesno("Confirmar", f"Trocar para a branch '{name}'?"):
            return
        self.run_with_progress(lambda: self.controller.switch_branch(name), "Troca de branch")
        self.switch_branch_entry.delete(0, tk.END)
        self.refresh_all_tabs()

    def delete_branch_action(self):
        selected = self.branch_listbox.get(tk.ACTIVE)
        if not selected:
            return
        if not messagebox.askyesno("Confirmar exclusão", f"Excluir a branch '{selected}'?"):
            return
        self.run_with_progress(lambda: self.controller.delete_branch(selected, force=False), "Excluir branch")
        self.refresh_branch_tab()
        self.refresh_merge_tab()

    def rename_branch_action(self):
        old_name = self.rename_old_entry.get().strip()
        new_name = self.rename_new_entry.get().strip()
        if not old_name or not new_name:
            return
        if not messagebox.askyesno("Confirmar", f"Renomear '{old_name}' para '{new_name}'?"):
            return
        self.run_with_progress(lambda: self.controller.rename_branch(old_name, new_name), "Renomear branch")
        self.rename_old_entry.delete(0, tk.END)
        self.rename_new_entry.delete(0, tk.END)
        self.refresh_branch_tab()
        self.refresh_merge_tab()

    def merge_action(self):
        source = self.merge_source.get().strip()
        target = self.merge_target.get().strip()
        if not source or not target:
            messagebox.showwarning("Dados incompletos", "Selecione origem e destino para o merge.")
            return
        if not messagebox.askyesno("Confirmar merge", f"Fazer merge de '{source}' em '{target}'?"):
            return
        self.run_with_progress(lambda: self.controller.merge_branch(source, target), "Merge")
        self.refresh_all_tabs()

    def push_action(self):
        self.run_with_progress(self.controller.push, "Push")
        self.refresh_dashboard()

    def pull_action(self):
        self.run_with_progress(self.controller.pull, "Pull")
        self.refresh_dashboard()

    def fetch_action(self):
        self.run_with_progress(self.controller.fetch, "Fetch")
        self.refresh_dashboard()

    def checkout_action(self):
        ref = self.history_ref.get().strip()
        if not ref:
            return
        if not messagebox.askyesno("Confirmar checkout", f"Deseja fazer checkout em '{ref}'?"):
            return
        self.run_with_progress(lambda: self.controller.checkout_ref(ref), "Checkout")
        self.history_ref.delete(0, tk.END)
        self.refresh_all_tabs()

    def revert_action(self):
        ref = self.history_ref.get().strip()
        if not ref:
            return
        if not messagebox.askyesno("Confirmar revert", f"Reverter o commit '{ref}'?"):
            return
        self.run_with_progress(lambda: self.controller.revert_commit(ref), "Revert")
        self.history_ref.delete(0, tk.END)
        self.refresh_all_tabs()

    def cherry_pick_action(self):
        ref = self.history_ref.get().strip()
        if not ref:
            return
        if not messagebox.askyesno("Confirmar cherry-pick", f"Aplicar cherry-pick de '{ref}'?"):
            return
        self.run_with_progress(lambda: self.controller.cherry_pick(ref), "Cherry-pick")
        self.history_ref.delete(0, tk.END)
        self.refresh_all_tabs()

    def set_name_action(self):
        name = self.git_name_entry.get().strip()
        if not name:
            return
        self.run_with_progress(lambda: self.controller.set_user_name(name), "Configurar nome")

    def set_email_action(self):
        email = self.git_email_entry.get().strip()
        if not email:
            return
        self.run_with_progress(lambda: self.controller.set_user_email(email), "Configurar e-mail")

    def set_remote_action(self):
        url = self.remote_origin_entry.get().strip()
        if not url:
            return
        self.run_with_progress(lambda: self.controller.set_remote_origin(url), "Configurar remote")

    def run_with_progress(self, action, description):
        self.progress.pack(fill="x", padx=10, pady=5)
        self.progress.start(10)
        self.set_status(f"Executando {description}...")
        self.root.update_idletasks()
        try:
            code, output = action()
            self.show_output(output, success=code == 0)
            if code == 0:
                self.set_status(f"{description} concluído")
            else:
                self.set_status(f"Erro em {description}")
        except Exception as exc:
            self.show_output(str(exc), success=False)
            self.set_status("Erro inesperado")
        finally:
            self.progress.stop()
            self.progress.pack_forget()

    def show_output(self, text, success=True):
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", tk.END)
        if success:
            prefix = "[OK] "
        else:
            prefix = "[ERRO] "
        self.output_text.insert(tk.END, prefix + text.strip() + "\n")
        self.output_text.configure(state="disabled")
        self.output_text.see(tk.END)

    def set_status(self, message):
        self.status_var.set(message)

    def set_text(self, widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, text)
        widget.configure(state="disabled")


def main():
    """Ponto de entrada da aplicação."""
    root = tk.Tk()
    GitDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

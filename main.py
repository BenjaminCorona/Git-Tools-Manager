#!/home/benco/Documentos/python-projects/git-tools/entornov/bin/python3
import subprocess
import inquirer
import sys
import os
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.prompt import Prompt
from rich.theme import Theme

# Configuración de tema personalizado
custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "command": "bold magenta"
})

console = Console(theme=custom_theme)

def run_command(command):
    """Ejecuta un comando de shell y devuelve la salida limpia."""
    try:
        result = subprocess.check_output(command, shell=True, text=True)
        return result.rstrip()
    except subprocess.CalledProcessError:
        return ""

def run_git_step(step_name, command):
    """Ejecuta un paso de git con spinner y manejo de errores."""
    with console.status(f"[bold yellow]{step_name}...[/bold yellow]", spinner="dots"):
        try:
            # Usamos subprocess.run para capturar salida y error
            process = subprocess.run(
                command, 
                shell=True, 
                check=True, 
                text=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE
            )
            console.print(f"[success]✔ {step_name} completado.[/success]")
            return True, process.stdout
        except subprocess.CalledProcessError as e:
            console.print(f"[error]✘ Error en {step_name}:[/error]")
            console.print(e.stderr)
            return False, e.stderr

def main():
    console.print(Panel.fit("[bold blue]Git Tools Manager[/bold blue]", subtitle="by Bencodev"))

    # 0. Pull inicial
    success, _ = run_git_step("Pull (Bajando cambios)", "git pull")
    if not success: return

    # 1. Obtener archivos
    status_output = run_command("git status -s")
    
    if not status_output:
        console.print("[success]✔ No hay cambios pendientes.[/success]")
        return

    # Dividimos por líneas
    files = [line for line in status_output.split('\n') if line]
    
    # 2. Selección
    console.print("[info]Detectados cambios en los siguientes archivos:[/info]")
    questions = [
        inquirer.Checkbox('selected_files',
            message="Selecciona los archivos (Espacio para marcar, Enter para confirmar)",
            choices=files,
            carousel=True
        ),
    ]
    
    answers = inquirer.prompt(questions)
    
    if not answers or not answers['selected_files']:
        console.print("[warning]✘ Operación cancelada.[/warning]")
        return

    # 3. Limpiar nombres
    files_to_add = []
    for f in answers['selected_files']:
        clean_name = f[3:] 
        files_to_add.append(f'"{clean_name}"')

    # 4. Git Add
    console.print(f"\n[info]✚ Agregando:[/info] [command]{', '.join(files_to_add)}[/command]...")
    run_command(f"git add {' '.join(files_to_add)}")

    # 5. Commit y Push
    commit_msg = Prompt.ask("[bold cyan]✎ Mensaje del commit[/bold cyan]")

    while True:
        # Usamos un panel para mostrar la confirmación de manera bonita
        console.print(Panel(f"[bold white]{commit_msg}[/bold white]", title="[bold yellow]Confirmar Commit[/bold yellow]", expand=False))
        
        confirm_q = [
            inquirer.List('confirmation',
                message="¿Qué deseas hacer?",
                choices=['Confirmar', 'Editar mensaje', 'Cancelar'],
            ),
        ]
        answer = inquirer.prompt(confirm_q)
        
        if not answer:
            return

        if answer['confirmation'] == 'Confirmar':
            if not commit_msg:
                console.print("[error]✘ El mensaje no puede estar vacío.[/error]")
                commit_msg = Prompt.ask("[bold cyan]✎ Mensaje del commit[/bold cyan]")
                continue
            break
        elif answer['confirmation'] == 'Editar mensaje':
            commit_msg = Prompt.ask("[bold cyan]✎ Nuevo mensaje[/bold cyan]")
        else:
            console.print("[warning]✘ Operación cancelada.[/warning]")
            return

    console.print("\n[bold green]➤ Iniciando proceso de subida...[/bold green]")
    
    # Ejecutar pasos con animación
    success, _ = run_git_step("Commit", f'git commit -m "{commit_msg}"')
    if not success: return

    success, _ = run_git_step("Pull (Actualizando)", "git pull")
    if not success: return

    success, _ = run_git_step("Push (Subiendo)", "git push")
    if not success: return

    console.print(Panel("[bold green]★ ¡Todo listo! Cambios subidos exitosamente.[/bold green]"))

if __name__ == "__main__":
    main()
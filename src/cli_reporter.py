"""CLI彩色报表输出"""
from typing import List, Dict
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box
from .models import FatigueIndex, RiskLevel, ScheduleRecommendation, Doctor

class CLIReporter:
    def __init__(self, console: Console = None):
        self.console = console or Console()

    def print_banner(self):
        """打印标题"""
        banner = Text()
        banner.append("=" * 60, style="bold cyan")
        banner.append("\n")
        banner.append("  科室疲劳感知智能排班辅助系统", style="bold magenta")
        banner.append("\n")
        banner.append("=" * 60, style="bold cyan")
        self.console.print(banner)

    def print_fatigue_ranking(self, fatigue_indices: List[FatigueIndex], doctors: Dict[str, Doctor]):
        """打印疲劳指数排名表"""
        table = Table(title="\n[bold]医生疲劳指数排名[/bold]", box=box.ROUNDED)

        table.add_column("排名", justify="center", style="cyan")
        table.add_column("工号", justify="center")
        table.add_column("姓名", justify="center")
        table.add_column("科室", justify="center")
        table.add_column("疲劳指数", justify="center", style="yellow")
        table.add_column("风险等级", justify="center")
        table.add_column("7天工作量", justify="center")
        table.add_column("连续值班", justify="center")

        # 按指数排序
        sorted_indices = sorted(fatigue_indices, key=lambda x: x.index_value, reverse=True)

        for rank, fi in enumerate(sorted_indices, 1):
            doctor = doctors.get(fi.doctor_id)
            name = doctor.name if doctor else fi.doctor_id
            dept = doctor.dept if doctor else "未知"

            # 风险等级颜色
            risk_style = self._get_risk_style(fi.risk_level)
            risk_text = f"[{risk_style}]{fi.risk_level.value}[/{risk_style}]"

            # 疲劳指数颜色
            index_style = self._get_index_style(fi.index_value)

            table.add_row(
                str(rank),
                fi.doctor_id,
                name,
                dept,
                f"[{index_style}]{fi.index_value:.1f}[/{index_style}]",
                risk_text,
                f"{fi.features.weighted_workload_7d:.1f}",
                f"{fi.features.continuous_shift_days}天"
            )

        self.console.print(table)

    def print_risk_alert(self, fatigue_indices: List[FatigueIndex]):
        """打印高风险告警"""
        high_risk = [fi for fi in fatigue_indices
                    if fi.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)]

        if high_risk:
            alert_text = Text()
            alert_text.append("\n[!] 高风险医生告警\n", style="bold red")

            for fi in high_risk:
                alert_text.append(f"  - {fi.doctor_id}: 疲劳指数 {fi.index_value:.1f} ({fi.risk_level.value})\n")
                for suggestion in fi.suggestions[:2]:
                    alert_text.append(f"    -> {suggestion}\n")

            self.console.print(Panel(alert_text, title="[bold red]告警[/bold red]",
                                     border_style="red"))

    def print_recommendations(self, recommendations: List[ScheduleRecommendation]):
        """打印排班优化建议"""
        if not recommendations:
            self.console.print("\n[green]当前排班无需调整[/green]")
            return

        table = Table(title="\n[bold]排班优化建议[/bold]", box=box.ROUNDED)

        table.add_column("工号", justify="center")
        table.add_column("当前指数", justify="center", style="yellow")
        table.add_column("建议班次", justify="center", style="green")
        table.add_column("原因", style="dim")

        for rec in recommendations:
            shift_names = "/".join([s.value for s in rec.recommended_shifts])
            table.add_row(
                rec.doctor_id,
                f"{rec.current_index:.1f}",
                f"[green]{shift_names}[/green]",
                rec.reason
            )

        self.console.print(table)

    def print_fairness_score(self, fairness_score: float):
        """打印公平性得分"""
        style = "green" if fairness_score >= 80 else "yellow" if fairness_score >= 60 else "red"
        self.console.print(Panel(
            f"[bold]排班公平性得分: [{style}]{fairness_score:.1f}[/{style}]\n"
            f"(满分100，越高越公平)",
            title="[bold]公平性评估[/bold]",
            border_style=style
        ))

    def _get_risk_style(self, risk: RiskLevel) -> str:
        mapping = {
            RiskLevel.LOW: "green",
            RiskLevel.MEDIUM: "yellow",
            RiskLevel.HIGH: "red",
            RiskLevel.CRITICAL: "bold red"
        }
        return mapping.get(risk, "white")

    def _get_index_style(self, index: float) -> str:
        if index < 30:
            return "green"
        elif index < 50:
            return "yellow"
        elif index < 70:
            return "red"
        else:
            return "bold red"
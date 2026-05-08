import ipywidgets as widgets
from IPython.display import display, HTML
import numpy as np

class ChatInterface():
    def __init__(self, chat):
        self.chat = chat
        self.chat_html = widgets.HTML(layout=widgets.Layout(width='100%'))
        self.user_input = widgets.Text(
            placeholder="Спросите агента...",
            layout=widgets.Layout(width='100%')
        )

    def _init_layout(self):
        self.style = """
        <style>
            .ui-container {
                width: 90% !important;
                margin: 0 auto !important;
                display: flex;
                flex-direction: column;
                gap: 12px;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            }
            
            .chat-box {
                height: 450px; 
                overflow-y: auto; 
                padding: 20px; 
                background: #ffffff;
                border: 1px solid #e0e0e0;
                border-radius: 24px;
                display: flex;
                flex-direction: column;
                gap: 12px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05);
                box-sizing: border-box;
            }

            .msg {
                max-width: 80%;
                padding: 10px 16px;
                border-radius: 18px;
                font-size: 15px;
                line-height: 1.4;
            }
            .user-msg {
                align-self: flex-end;
                background: #007aff;
                color: white;
                border-bottom-right-radius: 4px;
            }
            .agent-msg {
                align-self: flex-start;
                background: #f2f2f7;
                color: #1c1c1e;
                border-bottom-left-radius: 4px;
            }
            .typing-hint {
                color: #aaa; 
                font-size: 12px; 
                padding-left: 10px;
                font-style: italic;
            }

            /* Стили для поля ввода из вашей первой версии */
            .custom-input-container .widget-text {
                width: 100% !important;
                margin: 0 !important;
            }
            
            .custom-input-container input {
                border: 1px solid #e0e0e0 !important;
                border-radius: 30px !important;
                padding: 24px 20px !important;
                font-size: 16px !important;
                background: #ffffff !important;
                box-shadow: 0 4px 12px rgba(0,0,0,0.05) !important;
                box-sizing: border-box !important;
            }
        </style>
        """
        initial_msg = np.random.choice(['Что нового?', 'Как настроение?', 'Чем могу помочь?', 'Я знаю, что вы сделали прошлым летом'], p=[0.33, 0.33, 0.335, 0.005])
        
        self.chat_html.value = f"""
        {self.style}
        <div class="ui-container">
            <div id="chat-box-id" class="chat-box">
                <div id="placeholder" style="text-align:center;color:#ccc;margin:auto;font-size:24px;">{initial_msg}</div>
            </div>
        </div>
        """

    def _inject_js(self, js_code):
        display(HTML(f"<script>{js_code}</script>"))

    def add_message_to_ui(self, role, text):
        safe_text = text.replace("`", "\\`").replace("${", "\\${")
        
        if role == "user":
            html = f'<div class="msg user-msg">{safe_text}</div>'
        elif role == "typing":
            html = f'<div id="typing-indicator" class="typing-hint">{safe_text}</div>'
        else:
            html = f'<div class="msg agent-msg">{safe_text}</div>'

        js = f"""
        (function() {{
            var box = document.getElementById('chat-box-id');
            var placeholder = document.getElementById('placeholder');
            if (placeholder) placeholder.remove();
            
            var typing = document.getElementById('typing-indicator');
            if (typing) typing.remove();

            var div = document.createElement('div');
            div.innerHTML = `{html}`;
            box.appendChild(div.firstChild);
            
            box.scrollTo({{ top: box.scrollHeight, behavior: 'smooth' }});
        }})();
        """
        self._inject_js(js)

    def handle_submit(self, sender):
        text = sender.value.strip()
        if not text: return
        
        self.user_input.value = ""
        self.user_input.disabled = True
        
        self.add_message_to_ui("user", text)
        
        typing_text = np.random.choice(['Печатаю...', 'Сейчас отвечу...', 'Дайте подумать...', 'Ищу Сару Коннор...'], p=[0.3, 0.3, 0.3, 0.1])
        self.add_message_to_ui("typing", typing_text)
        
        try:
            response = self.chat(text)
            self.add_message_to_ui("agent", response)
        except Exception as e:
            self.add_message_to_ui("agent", f"Ошибка: {str(e)}")
        
        self.user_input.disabled = False
    
    def __call__(self):
        self._init_layout()
        self.user_input.on_submit(self.handle_submit)
        
        # Оборачиваем ввод в контейнеры
        input_styled = widgets.Box([self.user_input], layout=widgets.Layout(width='100%'))
        input_styled.add_class("custom-input-container")
        input_styled.add_class("ui-container")
        
        ui = widgets.VBox([self.chat_html, input_styled], layout=widgets.Layout(width='100%', grid_gap='8px'))
        display(ui)

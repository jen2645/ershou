from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from src.services.ai_service import AIService
import json

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/ai_chat')
def ai_chat():
    from src.config import Config
    api_key_configured = bool(Config.SILICONFLOW_API_KEY and Config.SILICONFLOW_API_KEY != "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
    return render_template('ai_chat.html', api_key_configured=api_key_configured)

@ai_bp.route('/api/ai/chat_assistant', methods=['POST'])
def ai_chat_assistant():
    user_message = request.form.get('message', '')
    
    if not user_message:
        return jsonify({'error': '请输入消息'}), 400
    
    conversation_history_str = request.form.get('history', '')
    conversation_history = []
    if conversation_history_str:
        try:
            conversation_history = json.loads(conversation_history_str)
        except:
            conversation_history = []
    
    user_info = {
        'logged_in': 'user_id' in session,
        'username': session.get('username', ''),
        'user_id': session.get('user_id', None)
    }
    
    web_search_enabled = request.form.get('web_search', 'false') == 'true'
    
    search_context = ""
    sources = []
    if web_search_enabled:
        search_results = AIService.web_search(user_message, max_results=5)
        if search_results:
            sources = search_results
            search_context = "\n\n[联网搜索获得的信息]：\n"
            for i, r in enumerate(search_results):
                search_context += f"{i+1}. {r['title']}\n   {r.get('body', '')[:200]}...\n   来源：{r.get('href', '')}\n\n"
    
    if search_context:
        enhanced_message = f"""用户问题：{user_message}

{search_context}

请根据以上联网搜索获得的信息，结合你的知识库来回答用户的问题。
如果搜索结果中有相关信息，请优先使用搜索结果。
请用有条理的方式回答，并适当引用信息来源。"""
    else:
        enhanced_message = user_message
    
    response = AIService.chat_assistant(enhanced_message, conversation_history=conversation_history, user_info=user_info)
    
    return jsonify({
        'response': response,
        'sources': sources if sources else []
    })

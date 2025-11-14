import operator
from datetime import datetime, timedelta
from langchain.messages import AIMessage
from langchain_cohere import ChatCohere
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.tools import tool
from typing_extensions import TypedDict
from typing import Optional, Dict, Any, List, Annotated, Literal
import vnstock
from dotenv import load_dotenv
load_dotenv()
llm = ChatCohere(
    model="command-r-plus-08-2024",
    temperature=0
)

@tool(description="Tra cứu thông tin tổng quan doanh nghiệp dựa theo mã chứng khoán")
def get_company_overview(ticker:str) -> Dict[str,Any]:
    """
    Lấy thông tin tổng quan về công ty theo mã chứng khoán.
    Sử dụng khi người dùng hỏi về thông tin công ty, ngành nghề, vốn hóa, địa chỉ, website.
    Args:
        ticker: Mã chứng khoán (vd: VNM, VCB, HPG)
    Returns:
        Dict chứa thông tin công ty
    """
    try:
        company = vnstock.Company(symbol=ticker.upper(),source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            company_overview = company.overview()
            if company_overview is not None and not company_overview.empty:
                result["overview"] = company_overview.to_dict('records')[0]
        except Exception as e:
            result["overview_error"] = f"Không lấy được overview: {str(e)}"
        return result

    except Exception as e:
        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}
@tool(description="Tra cứu thông tin hồ sơ doanh nghiệp")
def get_company_profile(ticker: str) -> Dict[str, Any]:
    """
        Lấy thông tin hồ sơ về công ty theo mã chứng khoán.
        Sử dụng khi người dùng hỏi về thông tin công ty như tên công ty, hồ sơ công ty, lịch sử phát triển ...
        Args:
            ticker: Mã chứng khoán (vd: VNM, VCB, HPG)
        Returns:
            Dict chứa hồ sơ công ty
    """
    try:
        company = vnstock.Company(symbol=ticker.upper(), source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            company_profile = company.profile()
            if company_profile is not None and not company_profile.empty:
                result["profile"] = company_profile.to_dict('records')
        except Exception as e:
            result["profile_error"] = f"Không lấy được overview: {str(e)}"
        return result
    except Exception as e:

        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}
@tool(description="Tra cứ thông tin về ban lãnh đa doanh nghiệp")
def get_company_officers(ticker: str) -> Dict[str, Any]:
    try:
        company = vnstock.Company(symbol=ticker.upper(), source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            company_officers = company.officers(filter_by='working')
            if company_officers is not None and not company_officers.empty:
                result["officers"] = company_officers.to_dict('records')
        except Exception as e:
            result["officers_error"] = f"Không lấy được overview: {str(e)}"
        return result
    except Exception as e:

        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}
@tool(description="Tra cứu thông tin về công ty con của doanh nghiệp")
def get_company_subsidiaries(ticker: str) -> Dict[str, Any]:
    try:
        company = vnstock.Company(symbol=ticker.upper(), source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            subsidiaries = company.subsidiaries()
            if subsidiaries is not None and not subsidiaries.empty:
                result["subsidiaries"] = subsidiaries.to_dict('records')
        except Exception as e:
            result["subsidiaries_error"] = f"Không lấy được overview: {str(e)}"
        return result
    except Exception as e:

        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}
@tool(description="Tra thông tin về cổ đông của doanh nghiệp")
def get_company_shareholders(ticker: str) -> Dict[str, Any]:
    try:
        company = vnstock.Company(symbol=ticker.upper(), source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            shareholders = company.shareholders().head()
            if shareholders is not None and not shareholders.empty:
                result["shareholders"] = shareholders.to_dict('records')
        except Exception as e:
            result["shareholders_error"] = f"Không lấy được overview: {str(e)}"
        return result
    except Exception as e:

        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}
@tool(description="Tra cứu các sự kiện của doanh nghiệp")
def get_company_events(ticker: str) -> Dict[str, Any]:
    try:
        company = vnstock.Company(symbol=ticker.upper(), source='TCBS')
        result = {
            "ticker": ticker.upper(),
            "success": True
        }
        try:
            events = company.events()
            if events is not None and not events.empty:
                result["events"] = events.to_dict('records')
        except Exception as e:
            result["events_error"] = f"Không lấy được overview: {str(e)}"
        return result


    except Exception as e:

        return {"error": f"Lỗi khi lấy thông tin công ty {ticker}: {str(e)}", "success": False}

@tool(description="Lấy dữ liệu giá lịch sử (open, high, low, close, volume) của mã chứng khoán. Hỗ trợ lọc theo ngày hoặc số ngày gần nhất")
def get_historical_prices(
        ticker: str,
        timeframe:str = "1D",
        start_date:Optional[str] = None,
        end_date:Optional[str] = None,
        days: Optional[int] = None
)-> Dict[str, Any]:
    """
        Lấy dữ liệu giá lịch sử (open, high, low, close, volume) của mã chứng khoán.
        Hỗ trợ lọc theo ngày hoặc số ngày gần nhất.

        Args:
            ticker: Mã chứng khoán
            start_date: Ngày bắt đầu
            end_date: Ngày kết thúc
            days: Số ngày gần nhất (nếu không có start_date/end_date)

        Returns:
            Dict chứa dữ liệu giá lịch sử
    """
    try:
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        if start_date is None:
            if days:
                start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            else:
                start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")
        quote = vnstock.Quote(symbol=ticker.upper(),source='VCI')
        df = quote.history(start=start_date, end=end_date,interval=timeframe)
        if df is None or df.empty:
            return {"error": f"Không có dữ liệu cho mã {ticker} trong khoảng thời gian này", "success": False}

        df = df.reset_index()
        records = df.to_dict('records')
        stats = {
            "highest_price": float(df['high'].max()),
            "lowest_price": float(df['low'].min()),
            "avg_close": float(df['close'].mean()),
            "avg_volume": float(df['volume'].mean()),
            "total_volume": float(df['volume'].sum()),
            "price_change": float(df['close'].iloc[-1] - df['close'].iloc[0]),
            "price_change_percent": float((df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0] * 100),
            "volatility": float(df['close'].std()),
            "first_close": float(df['close'].iloc[0]),
            "last_close": float(df['close'].iloc[-1])
        }
        return {
            "ticker": ticker.upper(),
            "interval": timeframe,
            "start_date": start_date,
            "end_date": end_date,
            "total_records": len(records),
            "data": records,
            "stats":stats,
            "success": True
        }
    except Exception as e:
        return {"error": f"Lỗi khi lấy dữ liệu giá {ticker}: {str(e)}", "success": False}

@tool(description="Tính chỉ số Simple Moving Average (SMA) cho mã chứng khoán. Chu kỳ mặc định là 20 ngày")
def calculate_sma(
        ticker: str,
        timeframe:str = "1D",
        window: int = 20,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: Optional[int] = None) -> Dict[str, Any]:
    """
    Tính Simple Moving Average (SMA) cho mã chứng khoán.

    Args:
        ticker: Mã chứng khoán
        window: Chu kỳ tính SMA
        start_date: Ngày bắt đầu
        end_date: Ngày kết thúc

    Returns:
        Dict chứa giá trị SMA
    """
    try:
        buffer_days = window + 30
        if start_date:
            buffer_start = (datetime.strptime(start_date, "%Y-%m-%d") - timedelta(days=buffer_days)).strftime(
                "%Y-%m-%d")
            display_start = start_date
        elif days:
            buffer_start = (datetime.now() - timedelta(days=buffer_days + days)).strftime("%Y-%m-%d")
            display_start =(datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        else:
            return {
                "error": "Vui lòng chỉ định start_date hoặc days (số ngày gần nhất)",
                "success": False
            }
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")

        quote = vnstock.Quote(symbol=ticker.upper(), source='VCI')
        df = quote.history(start=buffer_start, end=end_date,interval=timeframe)

        if df is None or df.empty:
            return {"error": f"Không có dữ liệu cho mã {ticker}", "success": False}

        df = df.reset_index()
        df['sma'] = df['close'].rolling(window=window).mean()
        df_display = df[df['time'] >= display_start].copy()
        df_display = df_display.dropna(subset=['sma'])
        if df_display.empty:
            return {
                "error": f"Không có dữ liệu SMA trong khoảng thời gian yêu cầu",
                "success": False
            }
        records = df_display[['time', 'close', 'sma']].dropna().to_dict('records')
        for record in records:
            record['close'] = float(record['close'])
            record['sma'] = round(float(record['sma']),2)
            record['time'] = record['time'].strftime("%Y-%m-%d %H:%M:%S") if hasattr(record['time'],'strftime') else str(record['time'])

        return {
            "ticker": ticker.upper(),
            "indicator": f"SMA-{window}",
            "window": window,
            "interval": timeframe,
            "data": records,
            "latest_sma": float(records[-1]['sma']) if records else None,
            "latest_close": float(records[-1]['close']) if records else None,
            "success": True
        }
    except Exception as e:
        return {"error": f"Lỗi khi tính SMA cho {ticker}: {str(e)}", "success": False}


@tool
def calculate_rsi(
        ticker: str,
        timeframe:str = "1D",
        window: int = 14,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        days: Optional[int] = None

) -> Dict[str, Any]:
    """
    Tính Relative Strength Index (RSI) cho mã chứng khoán.
    RSI > 70: Quá mua , RSI < 30: Quá bán.
    Chu kỳ mặc định: 14 ngày.

    Args:
        ticker: Mã chứng khoán
        window: Chu kỳ tính RSI
        start_date: Ngày bắt đầu
        end_date: Ngày kết thúc

    Returns:
        Dict chứa giá trị RSI và tín hiệu giao dịch
    """
    try:
        buffer_days = window + 30
        if start_date:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            buffer_start = (start_dt - timedelta(days=buffer_days)).strftime("%Y-%m-%d")
            display_start = start_date
        elif days:
            buffer_start = (datetime.now() - timedelta(days=days + buffer_days)).strftime("%Y-%m-%d")
            display_start = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        else:
            return {
                "error": "Vui lòng chỉ định start_date hoặc days (số ngày gần nhất)",
                "success": False
            }
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        quote = vnstock.Quote(symbol=ticker.upper(), source='VCI')
        df = quote.history(start=buffer_start, end=end_date,interval=timeframe)
        if df is None or df.empty:
            return {"error": f"Không có dữ liệu cho mã {ticker}", "success": False}

        df = df.reset_index()

        # Tính RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()

        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        df_display = df[df['time'] >= display_start].copy()
        df_display = df_display.dropna(subset=['rsi'])

        records = df_display[['time', 'close', 'rsi']].dropna().to_dict('records')
        for record in records:
            record['close'] = float(record['close'])
            record['rsi'] = round(float(record['rsi']), 2)
            record['time'] = record['time'].strftime("%Y-%m-%d %H:%M:%S") if hasattr(record['time'],'strftime') else str(record['time'])

        latest_rsi = float(records[-1]['rsi']) if records else None
        signal = ""
        if latest_rsi:
            if latest_rsi > 70:
                signal = "Quá mua"
            elif latest_rsi < 30:
                signal = "Quá bán"
            else:
                signal = "Trung tính"

        return {
            "ticker": ticker.upper(),
            "indicator": f"RSI-{window}",
            "interval":timeframe,
            "window": window,
            "data": records,
            "latest_rsi": latest_rsi,
            "signal": signal,
            "success": True
        }
    except Exception as e:
        return {"error": f"Lỗi khi tính RSI cho {ticker}: {str(e)}", "success": False}
tools = [get_company_overview,get_company_profile,get_company_officers,get_company_subsidiaries,get_company_events,get_company_shareholders, get_historical_prices, calculate_sma,calculate_rsi]
llm_with_tools = llm.bind_tools(tools)

class AgentState(TypedDict):
    """State của agent trong LangGraph"""
    messages: Annotated[List, operator.add]
    question: str
    final_answer: str
def call_model(state:AgentState) ->Dict:
    """
    Node gọi LLM với tools
    """
    messages = state['messages']
    response = llm_with_tools.invoke(messages)
    return {"messages":[response]}
def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    Điều kiện: tiếp tục gọi tools hoặc kết thúc
    """
    messages = state["messages"]
    last_message = messages[-1]
    # Nếu có tool calls, tiếp tục
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    # Nếu không, kết thúc
    return "end"


def format_final_answer(state: AgentState) -> Dict:
    """
    Node câu trả lời cuối cùng
    """
    messages = state["messages"]

    final_answer = ""
    for message in reversed(messages):
        if isinstance(message, AIMessage) and message.content:
            final_answer = message.content
            break

    return {"final_answer": final_answer}
def create_agent_graph():
    """
    Tạo Graph
    """
    workflow = StateGraph(AgentState)
    # Các node
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(tools))
    workflow.add_node("format_answer", format_final_answer)
    # Entry point
    workflow.set_entry_point("agent")
    # Cạnh điều kiện
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": "format_answer"
        }
    )
    workflow.add_edge("tools", "agent")
    workflow.add_edge("format_answer", END)
    return workflow.compile()
agent_graph = create_agent_graph()
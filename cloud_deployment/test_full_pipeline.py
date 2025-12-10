#!/usr/bin/env python3
"""测试完整的视频上传和处理流程"""

import requests
import time
import os
from pathlib import Path

SERVER = "http://175.178.203.220"
TEST_VIDEO = "/Users/qq/Documents/视频搬运app/1_edited_processed.mp4"

def test_full_pipeline():
    """测试完整的视频处理流程"""

    print("=" * 70)
    print("测试完整的视频上传和处理流程")
    print("=" * 70)

    # 1. 检查测试视频
    print("\n[1] 检查测试视频文件...")
    if not os.path.exists(TEST_VIDEO):
        print(f"❌ 测试视频不存在: {TEST_VIDEO}")
        return

    video_size = os.path.getsize(TEST_VIDEO) / (1024 * 1024)
    print(f"✅ 测试视频: {TEST_VIDEO}")
    print(f"   文件大小: {video_size:.2f} MB")

    # 2. 健康检查
    print("\n[2] API 健康检查...")
    try:
        response = requests.get(f"{SERVER}/health", timeout=5)
        if response.status_code == 200:
            print(f"✅ API 健康: {response.json()}")
        else:
            print(f"❌ API 健康检查失败: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ 无法连接到服务器: {e}")
        return

    # 3. 测试三种处理策略
    strategies = [
        ("douyin_standard", "抖音标准处理"),
        ("douyin_stealth", "抖音隐蔽处理"),
        ("douyin_aggressive", "抖音激进处理")
    ]

    results = {}

    for strategy, desc in strategies:
        print(f"\n{'=' * 70}")
        print(f"[3.{strategies.index((strategy, desc)) + 1}] 测试 {desc} 策略")
        print("=" * 70)

        try:
            # 打开视频文件
            with open(TEST_VIDEO, 'rb') as video_file:
                files = {
                    'file': ('test_video.mp4', video_file, 'video/mp4')
                }
                data = {
                    'strategy': strategy
                }

                print(f"\n上传视频 (策略: {strategy})...")
                print("请求发送中...")

                start_time = time.time()

                # 发送请求,增加超时时间(视频处理可能需要较长时间)
                response = requests.post(
                    f"{SERVER}/upload",
                    files=files,
                    data=data,
                    timeout=300  # 5分钟超时
                )

                elapsed_time = time.time() - start_time

                print(f"响应状态码: {response.status_code}")
                print(f"处理时间: {elapsed_time:.2f} 秒")

                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ 上传和处理成功!")
                    print(f"\n响应内容:")
                    print(f"  - 状态: {result.get('status', 'unknown')}")
                    print(f"  - 消息: {result.get('message', 'N/A')}")

                    if 'processed_video_url' in result:
                        print(f"  - 处理后视频URL: {result['processed_video_url']}")
                        results[strategy] = {
                            'success': True,
                            'url': result['processed_video_url'],
                            'time': elapsed_time
                        }
                    elif 'download_url' in result:
                        print(f"  - 下载URL: {result['download_url']}")
                        results[strategy] = {
                            'success': True,
                            'url': result['download_url'],
                            'time': elapsed_time
                        }
                    else:
                        print(f"  - 完整响应: {result}")
                        results[strategy] = {
                            'success': True,
                            'response': result,
                            'time': elapsed_time
                        }

                elif response.status_code == 400:
                    print(f"⚠️  请求错误 (400): {response.text}")
                    results[strategy] = {'success': False, 'error': 'Bad Request'}

                elif response.status_code == 500:
                    print(f"❌ 服务器错误 (500): {response.text}")
                    results[strategy] = {'success': False, 'error': 'Server Error'}

                else:
                    print(f"⚠️  未预期的状态码: {response.status_code}")
                    print(f"响应内容: {response.text[:500]}")
                    results[strategy] = {'success': False, 'error': f'Status {response.status_code}'}

        except requests.exceptions.Timeout:
            print(f"❌ 请求超时 (>300秒)")
            results[strategy] = {'success': False, 'error': 'Timeout'}

        except Exception as e:
            print(f"❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()
            results[strategy] = {'success': False, 'error': str(e)}

        # 每次测试之间等待一小段时间
        if strategy != strategies[-1][0]:
            print("\n等待5秒后进行下一个测试...")
            time.sleep(5)

    # 4. 总结
    print("\n" + "=" * 70)
    print("测试结果总结")
    print("=" * 70)

    success_count = sum(1 for r in results.values() if r.get('success', False))
    total_count = len(results)

    print(f"\n成功率: {success_count}/{total_count}")

    for strategy, result in results.items():
        status = "✅" if result.get('success', False) else "❌"
        print(f"\n{status} {strategy.upper()}")

        if result.get('success'):
            if 'time' in result:
                print(f"   处理时间: {result['time']:.2f}秒")
            if 'url' in result:
                print(f"   下载URL: {result['url']}")
            if 'response' in result:
                print(f"   响应: {result['response']}")
        else:
            print(f"   错误: {result.get('error', 'Unknown')}")

    # 5. 建议
    print("\n" + "=" * 70)
    print("建议和后续步骤")
    print("=" * 70)

    if success_count == total_count:
        print("\n✅✅✅ 所有测试通过!视频处理流程完全正常! ✅✅✅")
        print("\n后续步骤:")
        print("  1. 在 Flutter 应用中集成 API")
        print("  2. 测试从 Flutter 应用上传视频")
        print("  3. 验证下载处理后的视频")
        print("  4. 进行更多真实场景测试")

    elif success_count > 0:
        print(f"\n⚠️  部分测试成功 ({success_count}/{total_count})")
        print("\n需要检查:")
        for strategy, result in results.items():
            if not result.get('success', False):
                print(f"  - {strategy}: {result.get('error', 'Unknown error')}")

    else:
        print("\n❌ 所有测试失败")
        print("\n可能的原因:")
        print("  1. API 端点配置错误")
        print("  2. 视频处理代码存在问题")
        print("  3. FFmpeg 未正确安装或配置")
        print("  4. 服务器资源不足")
        print("\n建议:")
        print("  - 检查服务器日志: sudo journalctl -u video-api -n 50")
        print("  - 验证 FFmpeg 安装: ssh ubuntu@175.178.203.220 'ffmpeg -version'")

    print("\n" + "=" * 70)

if __name__ == "__main__":
    test_full_pipeline()
